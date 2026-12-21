import json
import time
import threading
from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Book
from .services.internet_archive import InternetArchiveProvider
from .services.source_resolver import SourceResolver


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class SourceResolverTests(SimpleTestCase):
    @override_settings(SOURCE_RESOLVER_DEADLINE_SECONDS=0.02)
    def test_overall_deadline_returns_partial_results(self):
        pilimi = MagicMock()
        pilimi.get_sources.return_value = [
            {"provider": "pilimi", "torrent_name": "archive.torrent"}
        ]

        internet_archive = MagicMock()

        def slow_provider(title, author, deadline):
            time.sleep(0.10)
            return [{"provider": "internet_archive"}]

        internet_archive.get_sources.side_effect = slow_provider
        book = Book(
            id=4,
            title="Deadline",
            author="Author",
            md5="abc",
        )

        started = time.perf_counter()
        result = SourceResolver(
            pilimi=pilimi,
            internet_archive=internet_archive,
        ).resolve(book)
        elapsed = time.perf_counter() - started

        self.assertLess(elapsed, 0.20)
        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(
            result["providers"]["internet_archive"]["status"],
            "failure",
        )

    def test_partial_results_are_kept_when_a_provider_fails(self):
        pilimi = MagicMock()
        pilimi.get_sources.return_value = [
            {"provider": "pilimi", "torrent_name": "archive.torrent"}
        ]

        internet_archive = MagicMock()
        internet_archive.get_sources.side_effect = RuntimeError(
            "network failure"
        )

        book = Book(
            id=1,
            title="I promessi sposi",
            author="Alessandro Manzoni",
            md5="abc",
        )

        result = SourceResolver(
            pilimi=pilimi,
            internet_archive=internet_archive,
        ).resolve(book)

        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(
            result["providers"]["pilimi"]["status"],
            "ok",
        )
        self.assertEqual(
            result["providers"]["internet_archive"]["status"],
            "failure",
        )

    def test_missing_md5_skips_local_provider(self):
        pilimi = MagicMock()
        internet_archive = MagicMock()
        internet_archive.get_sources.return_value = []
        book = Book(
            id=2,
            title="Titolo",
            author="Autore",
            md5=None,
        )

        result = SourceResolver(
            pilimi=pilimi,
            internet_archive=internet_archive,
        ).resolve(book)

        pilimi.get_sources.assert_not_called()
        self.assertEqual(
            result["providers"]["pilimi"]["status"],
            "skipped",
        )

    def test_missing_author_skips_internet_archive(self):
        pilimi = MagicMock()
        pilimi.get_sources.return_value = []
        internet_archive = MagicMock()
        book = Book(
            id=3,
            title="Titolo",
            author=None,
            md5="abc",
        )

        result = SourceResolver(
            pilimi=pilimi,
            internet_archive=internet_archive,
        ).resolve(book)

        internet_archive.get_sources.assert_not_called()
        self.assertEqual(
            result["providers"]["internet_archive"]["status"],
            "skipped",
        )


class InternetArchiveProviderTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    @patch("catalog.services.internet_archive.request.urlopen")
    def test_public_domain_pdf_result_is_normalized(self, urlopen):
        urlopen.side_effect = [
            FakeResponse(
                {
                    "response": {
                        "docs": [
                            {"identifier": "bub_gb_YhUoAAAAYAAJ"}
                        ]
                    }
                }
            ),
            FakeResponse(
                {
                    "metadata": {
                        "title": "I promessi sposi",
                        "creator": "Alessandro Manzoni",
                        "date": "1833",
                        "rights": "Public Domain Mark",
                    },
                    "files": [
                        {"name": "book.pdf"},
                        {"name": "book.torrent"},
                    ],
                }
            ),
        ]

        provider = InternetArchiveProvider()
        results = provider.get_sources(
            "I promessi sposi",
            "Alessandro Manzoni",
        )

        self.assertEqual(len(results), 1)
        result = results[0]
        self.assertEqual(result["external_id"], "bub_gb_YhUoAAAAYAAJ")
        self.assertEqual(result["year"], "1833")
        self.assertEqual(result["formats"], ["PDF"])
        self.assertEqual(result["rights_status"], "public_domain")
        self.assertEqual(result["availability_status"], "unverified")
        self.assertEqual(
            result["match_type"],
            "bibliographic_match",
        )
        self.assertIn("https://archive.org/download/", result["torrent_url"])

    @patch("catalog.services.internet_archive.request.urlopen")
    def test_restricted_result_does_not_expose_torrent_url(self, urlopen):
        urlopen.side_effect = [
            FakeResponse(
                {
                    "response": {
                        "docs": [
                            {"identifier": "restricted-item"}
                        ]
                    }
                }
            ),
            FakeResponse(
                {
                    "metadata": {
                        "title": "Restricted title",
                        "creator": "Author",
                        "rights": "Restricted",
                        "access-restricted-item": "true",
                    },
                    "files": [{"name": "restricted.torrent"}],
                }
            ),
        ]

        result = InternetArchiveProvider().get_sources(
            "Restricted title",
            "Author",
        )[0]

        self.assertEqual(result["rights_status"], "restricted")
        self.assertIsNone(result["torrent_url"])

    def test_metadata_requests_use_bounded_concurrency(self):
        identifiers = [
            {"identifier": f"item-{index}"}
            for index in range(9)
        ]
        active = 0
        maximum_active = 0
        lock = threading.Lock()

        def fetch_metadata(provider, identifier, deadline):
            nonlocal active, maximum_active
            with lock:
                active += 1
                maximum_active = max(maximum_active, active)
            time.sleep(0.02)
            with lock:
                active -= 1
            return {
                "metadata": {
                    "title": "Concurrent",
                    "creator": "Author",
                },
                "files": [],
            }

        with (
            patch.object(
                InternetArchiveProvider,
                "_fetch_json",
                return_value={"response": {"docs": identifiers}},
            ),
            patch.object(
                InternetArchiveProvider,
                "_get_metadata",
                autospec=True,
                side_effect=fetch_metadata,
            ),
        ):
            results = InternetArchiveProvider().get_sources(
                "Concurrent",
                "Author",
            )

        self.assertEqual(len(results), 9)
        self.assertLessEqual(maximum_active, 5)

    def test_partial_metadata_results_are_returned_and_not_cached(self):
        identifiers = [
            {"identifier": "item-ok"},
            {"identifier": "item-failure"},
        ]

        def fetch_metadata(provider, identifier, deadline):
            if identifier == "item-failure":
                raise TimeoutError("metadata timeout")
            return {
                "metadata": {
                    "title": "Partial",
                    "creator": "Author",
                },
                "files": [],
            }

        with (
            patch.object(
                InternetArchiveProvider,
                "_fetch_json",
                return_value={"response": {"docs": identifiers}},
            ),
            patch.object(
                InternetArchiveProvider,
                "_get_metadata",
                autospec=True,
                side_effect=fetch_metadata,
            ),
        ):
            provider = InternetArchiveProvider()
            first = provider.get_sources("Partial", "Author")
            second = provider.get_sources("Partial", "Author")

        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)

    @override_settings(SOURCE_RESOLVER_CACHE_TTL_SECONDS=0)
    def test_cache_expiration_for_zero_ttl(self):
        with patch.object(
            InternetArchiveProvider,
            "_fetch_json",
            return_value={"response": {"docs": []}},
        ) as fetch_json:
            provider = InternetArchiveProvider()
            provider.get_sources("Uncached", "Author")
            provider.get_sources("Uncached", "Author")

        self.assertEqual(fetch_json.call_count, 2)

    @override_settings(SOURCE_RESOLVER_CACHE_TTL_SECONDS=3600)
    def test_cache_hit_avoids_repeated_provider_requests(self):
        with patch.object(
            InternetArchiveProvider,
            "_fetch_json",
            return_value={"response": {"docs": []}},
        ) as fetch_json:
            provider = InternetArchiveProvider()
            provider.get_sources("Cached", "Author")
            provider.get_sources("Cached", "Author")

        self.assertEqual(fetch_json.call_count, 1)


class BookSourcesViewTests(SimpleTestCase):
    @patch("catalog.views.SourceResolver")
    @patch("catalog.models.Book.objects.using")
    def test_sources_endpoint_returns_normalized_payload(
        self,
        using,
        resolver_class,
    ):
        using.return_value.get.return_value = Book(
            id=123,
            title="I promessi sposi",
            author="Alessandro Manzoni",
            md5="abc",
        )
        resolver_class.return_value.resolve.return_value = {
            "book_id": 123,
            "sources": [],
            "providers": {
                "pilimi": {"status": "ok", "error": None},
                "internet_archive": {
                    "status": "ok",
                    "error": None,
                },
            },
        }

        response = APIClient().get(
            reverse("catalog:book-sources", args=[123])
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("sources", response.json())

    @patch("catalog.models.Book.objects.using")
    def test_sources_endpoint_returns_not_found(self, using):
        using.return_value.get.side_effect = Book.DoesNotExist

        response = APIClient().get(
            reverse("catalog:book-sources", args=[999])
        )

        self.assertEqual(response.status_code, 404)
