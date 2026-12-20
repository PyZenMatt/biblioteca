from .internet_archive import InternetArchiveProvider
from .pilimi import PilimiProvider


class SourceResolver:
    def __init__(self, pilimi=None, internet_archive=None):
        self.pilimi = pilimi or PilimiProvider()
        self.internet_archive = (
            internet_archive or InternetArchiveProvider()
        )

    def resolve(self, book):
        sources = []
        provider_statuses = {}

        if book.md5:
            try:
                pilimi_sources = self.pilimi.get_sources(book.md5)
                provider_statuses["pilimi"] = {
                    "status": "ok",
                    "error": None,
                }
                sources.extend(pilimi_sources)
            except Exception as error:
                provider_statuses["pilimi"] = {
                    "status": "failure",
                    "error": str(error),
                }
        else:
            provider_statuses["pilimi"] = {
                "status": "skipped",
                "error": None,
            }

        if book.title and book.author:
            try:
                internet_sources = self.internet_archive.get_sources(
                    book.title,
                    book.author,
                )
                provider_statuses["internet_archive"] = {
                    "status": "ok",
                    "error": None,
                }
                sources.extend(internet_sources)
            except Exception as error:
                provider_statuses["internet_archive"] = {
                    "status": "failure",
                    "error": str(error),
                }
        else:
            provider_statuses["internet_archive"] = {
                "status": "skipped",
                "error": None,
            }

        return {
            "book_id": book.id,
            "sources": sources,
            "providers": provider_statuses,
        }
