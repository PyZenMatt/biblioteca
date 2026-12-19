# Architecture

## Repository structure

- `backend/`: Django project and Django REST Framework API.
- `frontend/`: React, TypeScript, and Vite client.
- `metadata/`: catalog data assets and catalog-generation scripts.
- `docs/`: product, architecture, roadmap, and process documentation.
- `guidelines/`: project governance and issue specifications.

This document describes verified source structure. It does not infer runtime state
unless runtime verification is identified separately.

## Backend architecture

The Django project uses the `config` project package and the following local apps:

- `catalog`: read-only catalog model, serializers, search service, and API views.
- `accounts`: application user model.
- `library`: application library area; its model and views are not yet implemented.

The catalog database is separate from the application database. The catalog model uses
`managed = False` and maps to the existing `books` table.

## Frontend architecture

The frontend uses React Router for page navigation and TanStack Query for server state.
The API client uses the native Fetch API.

Key boundaries are:

- `src/api/`: HTTP endpoints and fetch behavior.
- `src/hooks/`: query hooks and cache keys.
- `src/pages/`: route-level pages.
- `src/components/`: reusable UI components.
- `src/types/`: TypeScript response and entity types.

## API boundaries

The backend exposes catalog routes below `/api/catalog/`:

- `search/`: validates search parameters, counts matches, and returns paginated results.
- `books/<id>/`: retrieves one catalog record.

The search API preserves the existing JSON contracts. It validates query length,
page number, and page size before querying SQLite.

## Database separation

Two SQLite databases have distinct roles:

- `backend/db.sqlite3` stores Django application data.
- `metadata/catalog.sqlite` stores read-only bibliographic catalog data.

Django configures `metadata/catalog.sqlite` with SQLite URI read-only mode.
`CatalogRouter` directs catalog reads and writes away from migrations and normal catalog
model writes. Database migration commands must not target or rebuild catalog data.

## Bibliographic search architecture

The catalog pipeline creates:

- a `books` table containing bibliographic metadata;
- a `books_fts` SQLite FTS5 virtual table;
- FTS5 Unicode indexing with a diacritic-removal tokenizer.

Backend search parameterizes the FTS5 `MATCH` expression, orders matches by BM25
ranking, and combines the result with full record metadata. Invalid FTS5 expressions
are translated into a controlled HTTP 400 response when recognized by the existing view.

## Catalog generation pipeline

The scripts in `metadata/scripts/` show the current catalog-generation flow:

1. `build_catalog.py` reads `metadata/italian.parquet` with DuckDB.
2. It filters EPUB and PDF records with non-empty titles.
3. It creates or populates `metadata/catalog.sqlite`.
4. `build_search_index.py` creates and rebuilds `books_fts`.

These scripts describe existing maintenance tooling. Running them can modify catalog
data and is outside routine application development and BIB-001.

## Data flow

```text
Parquet dataset
    -> catalog generation script
    -> catalog.sqlite
    -> SQLite FTS5 books_fts
    -> Django catalog search service
    -> Django REST Framework
    -> React query hooks
    -> catalog UI
```

## Existing architectural limitations

- The catalog is tied to SQLite and FTS5.
- Catalog identifiers are existing database identifiers and have not been hardened as
  stable public identifiers.
- The catalog generation scripts contain environment-specific absolute path assumptions.
- The personal library implementation is incomplete.
- Search remains a basic FTS5 query interface rather than an advanced search system.
- Application tests and frontend tests are not yet established as a complete foundation.
