import sqlite3
from pathlib import Path
from time import perf_counter

DB_PATH = Path.home() / "Biblioteca/metadata/catalog.sqlite"

con = sqlite3.connect(DB_PATH)
con.row_factory = sqlite3.Row

print("CATALOGO BIBLIOGRAFICO ITALIANO")
print("Digita 'exit' per uscire.")

try:
    while True:
        query = input("\nCerca > ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        start = perf_counter()

        try:
            results = con.execute("""
                SELECT
                    b.id,
                    b.title,
                    b.author,
                    b.publisher,
                    b.year,
                    b.extension
                FROM books_fts
                JOIN books AS b ON b.id = books_fts.rowid
                WHERE books_fts MATCH ?
                ORDER BY bm25(books_fts, 10, 5, 2, 1)
                LIMIT 20
            """, (query,)).fetchall()

            for row in results:
                print(
                    f"\n[{row['id']}] {row['title']}\n"
                    f"    Autore: {row['author'] or '-'}\n"
                    f"    Editore: {row['publisher'] or '-'}\n"
                    f"    Anno: {row['year'] or '-'}\n"
                    f"    Formato: {row['extension']}"
                )

            elapsed = perf_counter() - start

            print(f"\n{len(results)} risultati mostrati")
            print(f"Tempo: {elapsed:.4f} secondi")

        except sqlite3.OperationalError as error:
            print(f"Errore nella ricerca: {error}")

except (KeyboardInterrupt, EOFError):
    pass

finally:
    con.close()

