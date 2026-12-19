import duckdb
import sqlite3
from pathlib import Path

BASE_DIR = Path.home() / "Biblioteca/metadata"
PARQUET_PATH = BASE_DIR / "italian.parquet"
DB_PATH = BASE_DIR / "catalog.sqlite"

BATCH_SIZE = 10000

duck = duckdb.connect()
sqlite = sqlite3.connect(DB_PATH)

print("Lettura del catalogo Parquet...")

query = duck.execute("""
    SELECT
        title,
        author,
        publisher,
        year,
        language,
        extension,
        filesize,
        md5,
        description,
        series,
        volume,
        edition,
        pages
    FROM read_parquet(?)
    WHERE lower(trim(extension)) IN ('epub', 'pdf')
      AND title IS NOT NULL
      AND lower(trim(title)) NOT IN ('', 'unknown')
""", [str(PARQUET_PATH)])

sqlite.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY,
        title TEXT,
        author TEXT,
        publisher TEXT,
        year TEXT,
        language TEXT,
        extension TEXT,
        filesize INTEGER,
        md5 TEXT,
        description TEXT,
        series TEXT,
        volume TEXT,
        edition TEXT,
        pages TEXT
    )
""")

if sqlite.execute("SELECT COUNT(*) FROM books").fetchone()[0]:
    sqlite.close()
    duck.close()
    raise SystemExit("Il catalogo contiene già dei record.")

insert_sql = """
    INSERT INTO books (
        title, author, publisher, year, language,
        extension, filesize, md5, description,
        series, volume, edition, pages
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

total = 0

try:
    with sqlite:
        while True:
            rows = query.fetchmany(BATCH_SIZE)

            if not rows:
                break

            sqlite.executemany(insert_sql, rows)
            total += len(rows)

            print(f"Record elaborati: {total:,}", flush=True)

        print("Creazione degli indici...")

        for column in ("title", "author", "publisher", "extension"):
            sqlite.execute(f"""
                CREATE INDEX IF NOT EXISTS idx_books_{column}
                ON books({column})
            """)

    print(f"Importazione completata: {total:,} record")

finally:
    sqlite.close()
    duck.close()

print(f"Database: {DB_PATH}")
print(f"Dimensione: {DB_PATH.stat().st_size / 1024**2:.2f} MiB")
