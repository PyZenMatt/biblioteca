import sqlite3
from pathlib import Path
from time import perf_counter

DB_PATH = Path.home() / "Biblioteca/metadata/catalog.sqlite"

start = perf_counter()
con = sqlite3.connect(DB_PATH)

try:
    with con:
        print("Creazione della tabella FTS5...", flush=True)

        con.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS books_fts
            USING fts5(
                title,
                author,
                publisher,
                description,
                content='books',
                content_rowid='id',
                tokenize='unicode61 remove_diacritics 2'
            )
        """)

        print("Indicizzazione dei metadati...", flush=True)

        con.execute("""
            INSERT INTO books_fts(books_fts)
            VALUES ('rebuild')
        """)

        print("Verifica dell'indice...", flush=True)

        con.execute("""
            INSERT INTO books_fts(books_fts, rank)
            VALUES ('integrity-check', 1)
        """)

    print("Indicizzazione completata.")
    print(f"Tempo: {perf_counter() - start:.2f} secondi")

finally:
    con.close()

print(f"Dimensione database: {DB_PATH.stat().st_size / 1024**2:.2f} MiB")
