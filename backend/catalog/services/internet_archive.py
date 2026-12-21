import json
import hashlib
import time
from concurrent import futures
from threading import BoundedSemaphore
from urllib import parse, request

from django.conf import settings
from django.core.cache import cache


ADVANCED_SEARCH_URL = "https://archive.org/advancedsearch.php"
METADATA_URL = "https://archive.org/metadata/"

_MISSING = object()
_METADATA_EXECUTOR = futures.ThreadPoolExecutor(
    max_workers=settings.SOURCE_RESOLVER_MAX_WORKERS
)
_EXTERNAL_REQUEST_SEMAPHORE = BoundedSemaphore(
    settings.SOURCE_RESOLVER_MAX_WORKERS
)


class InternetArchiveProvider:
    name = "internet_archive"

    def get_sources(self, title, author, deadline=None):
        title = title.strip() if title else ""
        author = author.strip() if author else ""
        if not title or not author:
            return []

        digest = hashlib.sha256(
            f"{title.casefold()}|{author.casefold()}".encode("utf-8")
        ).hexdigest()
        provider_cache_key = (
            f"source-resolver:internet_archive:"
            f"bibliographic:{digest}"
        )
        cached = cache.get(provider_cache_key, _MISSING)
        if cached is not _MISSING:
            return cached

        if deadline is None:
            deadline = (
                time.monotonic()
                + settings.SOURCE_RESOLVER_DEADLINE_SECONDS
            )
        if time.monotonic() >= deadline:
            raise TimeoutError("resolver deadline exceeded")

        query = f'title:"{title}" AND creator:"{author}"'
        search_url = (
            ADVANCED_SEARCH_URL
            + "?"
            + parse.urlencode(
                {
                    "q": query,
                    "fl[]": "identifier",
                    "rows": "20",
                    "output": "json",
                },
                doseq=True,
            )
        )

        search_data = self._fetch_json(search_url, deadline)

        identifiers = [
            item["identifier"]
            for item in search_data.get("response", {}).get("docs", [])
            if item.get("identifier")
        ]

        if not identifiers:
            cache.set(
                provider_cache_key,
                [],
                timeout=settings.SOURCE_RESOLVER_CACHE_TTL_SECONDS,
            )
            return []

        metadata_futures = {
            _METADATA_EXECUTOR.submit(
                self._get_metadata,
                identifier,
                deadline,
            ): identifier
            for identifier in identifiers
        }
        metadata_by_identifier = {}
        complete = True

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            for future in metadata_futures:
                future.cancel()
            raise TimeoutError("resolver deadline exceeded")

        try:
            for future in futures.as_completed(
                metadata_futures,
                timeout=remaining,
            ):
                identifier = metadata_futures[future]
                try:
                    metadata_by_identifier[identifier] = (
                        future.result()
                    )
                except Exception:
                    complete = False
        except futures.TimeoutError:
            complete = False
            for future in metadata_futures:
                if not future.done():
                    future.cancel()

        results = []
        for identifier in identifiers:
            metadata = metadata_by_identifier.get(identifier)
            if metadata is None:
                continue
            source = self._build_source(identifier, metadata)
            if source:
                results.append(source)

        if complete:
            cache.set(
                provider_cache_key,
                results,
                timeout=settings.SOURCE_RESOLVER_CACHE_TTL_SECONDS,
            )
        return results

    def _fetch_json(self, url, deadline):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("resolver deadline exceeded")

        if not _EXTERNAL_REQUEST_SEMAPHORE.acquire(
            timeout=remaining
        ):
            raise TimeoutError("resolver deadline exceeded")
        try:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("resolver deadline exceeded")
            with request.urlopen(
                url,
                timeout=min(
                    settings.SOURCE_RESOLVER_HTTP_TIMEOUT_SECONDS,
                    remaining,
                ),
            ) as response:
                return json.loads(
                    response.read().decode("utf-8")
                )
        finally:
            _EXTERNAL_REQUEST_SEMAPHORE.release()

    def _get_metadata(self, identifier, deadline):
        digest = hashlib.sha256(
            identifier.encode("utf-8")
        ).hexdigest()
        metadata_cache_key = (
            f"source-resolver:internet_archive:"
            f"metadata:{digest}"
        )
        cached = cache.get(metadata_cache_key, _MISSING)
        if cached is not _MISSING:
            return cached

        url = METADATA_URL + parse.quote(identifier, safe="")
        metadata = self._fetch_json(url, deadline)
        cache.set(
            metadata_cache_key,
            metadata,
            timeout=settings.SOURCE_RESOLVER_CACHE_TTL_SECONDS,
        )
        return metadata

    def _build_source(self, identifier, metadata):
        metadata_values = metadata.get("metadata", {})
        if not isinstance(metadata_values, dict):
            return None

        files = metadata.get("files", [])
        if not isinstance(files, list):
            files = []

        formats = []
        torrent_name = None
        for file_data in files:
            if not isinstance(file_data, dict):
                continue
            name = file_data.get("name")
            if not isinstance(name, str):
                continue
            lower_name = name.lower()
            if lower_name.endswith(".pdf") and "PDF" not in formats:
                formats.append("PDF")
            if lower_name.endswith(".epub") and "EPUB" not in formats:
                formats.append("EPUB")
            if (
                torrent_name is None
                and lower_name.endswith(".torrent")
            ):
                torrent_name = name

        rights_status = self._get_rights_status(metadata_values)
        access_restricted = self._has_access_restrictions(
            metadata_values
        )

        torrent_url = None
        if (
            torrent_name
            and rights_status in ("public_domain", "open_license")
            and not access_restricted
        ):
            torrent_url = (
                "https://archive.org/download/"
                + parse.quote(identifier, safe="")
                + "/"
                + parse.quote(torrent_name, safe="")
            )

        title = metadata_values.get("title")
        if isinstance(title, list):
            title = title[0] if title else None
        author = metadata_values.get("creator")
        if isinstance(author, list):
            author = author[0] if author else None
        year = metadata_values.get("date")
        if isinstance(year, str) and len(year) >= 4:
            year = year[:4]

        return {
            "provider": self.name,
            "external_id": identifier,
            "title": title if isinstance(title, str) else None,
            "author": author if isinstance(author, str) else None,
            "year": year if isinstance(year, str) else None,
            "formats": formats,
            "torrent_name": torrent_name,
            "torrent_url": torrent_url,
            "rights_status": rights_status,
            "availability_status": "unverified",
            "match_type": "bibliographic_match",
        }

    def _get_rights_status(self, metadata):
        declared = " ".join(
            str(metadata.get(key, ""))
            for key in (
                "licenseurl",
                "rights",
                "usageinfo",
                "access-restricted-item",
            )
        ).lower()

        if (
            "public domain" in declared
            or "publicdomain" in declared
            or "pdm" in declared
        ):
            return "public_domain"
        if (
            "creativecommons.org/licenses/"
            in declared
            or "open license" in declared
        ):
            return "open_license"
        if (
            "restricted" in declared
            or "in copyright" in declared
            or "copyright" in declared
        ):
            return "restricted"
        return "unknown"

    def _has_access_restrictions(self, metadata):
        for key in ("access-restricted-item", "restricted"):
            value = metadata.get(key)
            if value is not None:
                normalized = str(value).strip().lower()
                if normalized not in ("", "false", "0", "no", "none"):
                    return True
        for key in ("rights", "usageinfo"):
            value = str(metadata.get(key, "")).lower()
            if "restricted" in value or "access denied" in value:
                return True
        return False
