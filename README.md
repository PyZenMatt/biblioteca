# Biblioteca

Biblioteca is a local-first bibliographic catalog application for exploring an Italian
book catalog. It provides a web interface for searching bibliographic metadata and
viewing book details.

## Current functionality

- Search catalog records by title, author, publisher, or description using SQLite FTS5.
- Paginate search results.
- View individual book metadata.
- Use a React navigation shell with a catalog page and a library placeholder.

The personal library page currently displays placeholder content and does not yet
provide collection or account functionality.

## Technology stack

### Backend

- Python
- Django
- Django REST Framework
- SQLite, including SQLite FTS5
- Optional DuckDB tooling for catalog generation

### Frontend

- React
- TypeScript
- Vite
- React Router
- TanStack Query
- Native Fetch API

## Prerequisites

- Python 3.14 or a compatible Python environment
- Node.js and npm
- A populated `metadata/catalog.sqlite` catalog database
- The catalog's required FTS5 support

## Backend setup

Create a virtual environment and install the declared dependencies:

```bash
cd backend
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Create `backend/.env` from the example values:

```dotenv
DJANGO_SECRET_KEY=<development-secret>
```

Start the development server from the backend directory:

```bash
.venv/bin/python manage.py runserver
```

Backend routes are exposed below `/api/catalog/`.

## Frontend setup

Install dependencies and start Vite from the frontend directory:

```bash
cd frontend
npm install
npm run dev
```

Configure the frontend API origin with `VITE_API_URL`. The API client prefixes
backend endpoints with this value. A typical local value is:

```dotenv
VITE_API_URL=http://127.0.0.1:8000/api
```

## Development commands

Backend checks and tests:

```bash
cd backend
.venv/bin/python manage.py check
.venv/bin/python manage.py test
```

Frontend commands:

```bash
cd frontend
npm run lint
npm run build
npm run dev
```

## Catalog database requirements

The application separates application data from bibliographic catalog data:

- Django application data uses `backend/db.sqlite3`.
- Read-only catalog data uses `metadata/catalog.sqlite`.
- The catalog database must provide the `books` table and `books_fts` FTS5 virtual table.
- Catalog writes are disabled by the Django database router.

The catalog and Parquet datasets are existing data assets. Do not rebuild, modify,
recreate, or commit them for routine development. See [Architecture](docs/ARCHITECTURE.md)
for the generation pipeline.

## Known limitations

- The personal library is not implemented.
- Search behavior depends on SQLite FTS5 syntax and catalog availability.
- The catalog is read-only from the application.
- The catalog generation scripts contain environment-specific absolute path assumptions.
- The repository does not yet have a comprehensive automated test suite.
- Documentation is based on source inspection unless a runtime result is explicitly recorded.
