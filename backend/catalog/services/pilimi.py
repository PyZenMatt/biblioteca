from django.db import connections
from django.core.cache import cache
from django.conf import settings
import hashlib


class PilimiProvider:
    name = "pilimi"

    def get_sources(self, md5):
        normalized_md5 = md5.strip().lower() if md5 else ""
        if not normalized_md5:
            return []

        digest = hashlib.sha256(normalized_md5.encode("utf-8")).hexdigest()
        cache_key = f"source-resolver:pilimi:md5:{digest}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        with connections["sources"].cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    sr.id,
                    sr.zlibrary_id,
                    sr.md5,
                    sr.title,
                    sr.author,
                    sr.year,
                    sr.language,
                    sr.extension,
                    sr.filesize,
                    ta.torrent_name,
                    ta.availability_status
                FROM source_records AS sr
                JOIN torrent_archives AS ta
                    ON ta.id = sr.archive_id
                WHERE lower(trim(sr.md5)) = %s
                  AND ta.provider = %s
                ORDER BY sr.id
                """,
                [normalized_md5, self.name],
            )

            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

        results = []
        for values in rows:
            record = dict(zip(columns, values))
            formats = (
                [record["extension"].upper()]
                if record["extension"]
                else []
            )
            results.append(
                {
                    "provider": self.name,
                    "external_id": (
                        str(record["zlibrary_id"])
                        if record["zlibrary_id"] is not None
                        else None
                    ),
                    "title": record["title"],
                    "author": record["author"],
                    "year": record["year"],
                    "formats": formats,
                    "torrent_name": record["torrent_name"],
                    "torrent_url": None,
                    "rights_status": "unknown",
                    "availability_status": "unverified",
                    "match_type": "metadata_reference",
                }
            )
        cache.set(
            cache_key,
            results,
            timeout=settings.SOURCE_RESOLVER_CACHE_TTL_SECONDS,
        )
        return results
