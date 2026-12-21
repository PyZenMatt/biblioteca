import time
from concurrent import futures

from django.conf import settings

from .internet_archive import InternetArchiveProvider
from .pilimi import PilimiProvider


_PROVIDER_EXECUTOR = futures.ThreadPoolExecutor(max_workers=2)


class SourceResolver:
    def __init__(self, pilimi=None, internet_archive=None):
        self.pilimi = pilimi or PilimiProvider()
        self.internet_archive = (
            internet_archive or InternetArchiveProvider()
        )

    def resolve(self, book):
        sources = []
        provider_statuses = {}
        deadline = (
            time.monotonic()
            + settings.SOURCE_RESOLVER_DEADLINE_SECONDS
        )
        provider_futures = {}

        if book.md5:
            provider_futures["pilimi"] = _PROVIDER_EXECUTOR.submit(
                self.pilimi.get_sources,
                book.md5,
            )
        else:
            provider_statuses["pilimi"] = {
                "status": "skipped",
                "error": None,
            }

        if book.title and book.author:
            provider_futures["internet_archive"] = (
                _PROVIDER_EXECUTOR.submit(
                    self.internet_archive.get_sources,
                    book.title,
                    book.author,
                    deadline,
                )
            )
        else:
            provider_statuses["internet_archive"] = {
                "status": "skipped",
                "error": None,
            }

        for provider_name in ("pilimi", "internet_archive"):
            provider_future = provider_futures.get(provider_name)
            if provider_future is None:
                continue

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                provider_future.cancel()
                provider_statuses[provider_name] = {
                    "status": "failure",
                    "error": "timeout",
                }
                continue

            try:
                provider_sources = provider_future.result(
                    timeout=remaining
                )
                provider_statuses[provider_name] = {
                    "status": "ok",
                    "error": None,
                }
                sources.extend(provider_sources)
            except futures.TimeoutError:
                provider_future.cancel()
                provider_statuses[provider_name] = {
                    "status": "failure",
                    "error": "timeout",
                }
            except Exception as error:
                provider_statuses[provider_name] = {
                    "status": "failure",
                    "error": str(error),
                }

        for provider_future in provider_futures.values():
            if not provider_future.done():
                provider_future.cancel()

        return {
            "book_id": book.id,
            "sources": sources,
            "providers": provider_statuses,
        }
