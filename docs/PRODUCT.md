# Product

## Purpose

Biblioteca provides a local-first interface for searching a bibliographic catalog of
Italian books and ebooks. It is designed for personal or local use without requiring
the catalog to be uploaded to an external service.

## Local-first philosophy

- The bibliographic catalog remains local.
- Application state and the catalog are stored separately.
- The catalog is treated as read-only application data.
- Personal ebook contents and private library data are not used by the catalog API.
- External services are not required for catalog search.

## Current product scope

The existing MVP allows users to:

- Search bibliographic records.
- Filter the result view through a text query and pagination.
- Open a book detail page.
- Navigate between catalog and personal-library areas.

The application is not a complete personal-library manager. The "La mia biblioteca"
page is a placeholder.

## Existing functionality

- Catalog search through Django REST Framework.
- SQLite FTS5 full-text matching.
- BM25 ranking for search results.
- Search result counts and page calculations.
- Book detail lookup by catalog identifier.
- React UI with loading, empty, and error states.

## Planned functionality

The following work is approved backlog, not implemented product behavior:

- BIB-002: Existing Codebase Audit.
- BIB-003: Backend Testing Foundation.
- BIB-004: Frontend Testing Foundation.
- BIB-005: Catalog Integrity and Stable Identifiers.
- BIB-006: Advanced Search Backend.
- BIB-007: Advanced Search Frontend.

These entries describe future work and must not be interpreted as current capabilities.
