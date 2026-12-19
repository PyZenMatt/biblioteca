from django.db import connections


def search_books(query, limit=25, offset=0):
    query = query.strip()

    if not query:
        return []

    with connections["catalog"].cursor() as cursor:
        cursor.execute("""
            SELECT
                b.id,
                b.title,
                b.author,
                b.publisher,
                b.year,
                b.extension,
                bm25(books_fts, 10, 5, 2, 1) AS score
            FROM books_fts
            JOIN books AS b ON b.id = books_fts.rowid
            WHERE books_fts MATCH %s
            ORDER BY score, b.id
            LIMIT %s OFFSET %s
        """, [query, limit, offset])

        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

def count_books(query):
    with connections["catalog"].cursor() as cursor:
        cursor.execute("""
            SELECT COUNT(*)
            FROM books_fts
            WHERE books_fts MATCH %s
        """, [query])

        return cursor.fetchone()[0]