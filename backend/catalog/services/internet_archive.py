import json
from urllib import error, parse, request


ADVANCED_SEARCH_URL = "https://archive.org/advancedsearch.php"
METADATA_URL = "https://archive.org/metadata/"
REQUEST_TIMEOUT_SECONDS = 10


class InternetArchiveProvider:
    name = "internet_archive"

    def get_sources(self, title, author):
        title = title.strip() if title else ""
        author = author.strip() if author else ""
        if not title or not author:
            return []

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

        with request.urlopen(
            search_url,
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as response:
            search_data = json.loads(response.read().decode("utf-8"))

        identifiers = [
            item["identifier"]
            for item in search_data.get("response", {}).get("docs", [])
            if item.get("identifier")
        ]

        results = []
        for identifier in identifiers:
            metadata = self._get_metadata(identifier)
            source = self._build_source(identifier, metadata)
            if source:
                results.append(source)
        return results

    def _get_metadata(self, identifier):
        url = METADATA_URL + parse.quote(identifier, safe="")
        with request.urlopen(
            url,
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as response:
            return json.loads(response.read().decode("utf-8"))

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
