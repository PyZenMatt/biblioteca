import sqlite3
import sys
import tempfile
from pathlib import Path

try:
    import duckdb
except ModuleNotFoundError:
    script_base = Path(__file__).resolve().parents[1]
    for site_packages in (script_base / ".venv" / "lib").glob(
        "python*/site-packages"
    ):
        sys.path.insert(0, str(site_packages))
    import duckdb


BASE_DIR = Path(__file__).resolve().parents[1]
ITALIAN_PARQUET = BASE_DIR / "italian.parquet"
ORIGINAL_PARQUET_DIR = BASE_DIR / "raw" / "data"
OUTPUT_PATH = BASE_DIR / "sources.sqlite"

REQUIRED_FIELDS = {
    "zlibrary_id",
    "md5",
    "md5_reported",
    "title",
    "author",
    "year",
    "language",
    "extension",
    "filesize",
    "pilimi_torrent",
    "unavailable",
}

EXPECTED_ARCHIVES = 74
EXPECTED_SOURCE_RECORDS = 130900


def resolve_parquet_source() -> tuple[str, bool]:
    if ITALIAN_PARQUET.exists():
        con = duckdb.connect()
        try:
            columns = {
                row[0]
                for row in con.execute(
                    "DESCRIBE SELECT * FROM read_parquet(?)",
                    [str(ITALIAN_PARQUET)],
                ).fetchall()
            }
            if REQUIRED_FIELDS.issubset(columns):
                return str(ITALIAN_PARQUET), True
        finally:
            con.close()

    parquet_files = sorted(ORIGINAL_PARQUET_DIR.glob("*.parquet"))
    if not parquet_files:
        raise SystemExit("No suitable Italian Parquet source was found.")

    con = duckdb.connect()
    try:
        columns = {
            row[0]
            for row in con.execute(
                "DESCRIBE SELECT * FROM read_parquet(?)",
                [str(parquet_files[0])],
            ).fetchall()
        }
        if not REQUIRED_FIELDS.issubset(columns):
            raise SystemExit(
                "The original Parquet dataset lacks required source fields."
            )
    finally:
        con.close()

    return str(ORIGINAL_PARQUET_DIR / "*.parquet"), False


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE torrent_archives (
            id INTEGER PRIMARY KEY,
            provider TEXT NOT NULL,
            torrent_name TEXT NOT NULL,
            availability_status TEXT NOT NULL,
            UNIQUE (provider, torrent_name)
        );

        CREATE TABLE source_records (
            id INTEGER PRIMARY KEY,
            archive_id INTEGER NOT NULL,
            zlibrary_id BIGINT,
            md5 TEXT,
            md5_reported TEXT,
            unavailable INTEGER,
            title TEXT,
            author TEXT,
            year TEXT,
            language TEXT,
            extension TEXT,
            filesize BIGINT
        );

        CREATE INDEX idx_source_records_archive_id
            ON source_records (archive_id);
        CREATE INDEX idx_source_records_md5
            ON source_records (md5);
        CREATE INDEX idx_source_records_md5_reported
            ON source_records (md5_reported);
        CREATE INDEX idx_source_records_zlibrary_id
            ON source_records (zlibrary_id);
        """
    )


def build() -> None:
    if OUTPUT_PATH.exists():
        raise SystemExit(
            f"Refusing to overwrite existing derived database: {OUTPUT_PATH}"
        )

    parquet_source, is_single_file = resolve_parquet_source()

    with tempfile.TemporaryDirectory(
        dir=BASE_DIR,
        prefix=".sources-build-",
    ) as temp_dir:
        temp_database = Path(temp_dir) / "sources.sqlite"
        sqlite = sqlite3.connect(temp_database)
        duck = duckdb.connect()

        try:
            create_schema(sqlite)
            relation = "read_parquet(?)"
            rows = duck.execute(
                f"""
                SELECT
                    zlibrary_id,
                    md5,
                    md5_reported,
                    pilimi_torrent,
                    unavailable,
                    title,
                    author,
                    year,
                    language,
                    extension,
                    filesize
                FROM {relation}
                WHERE pilimi_torrent IS NOT NULL
                  AND trim(CAST(pilimi_torrent AS VARCHAR)) != ''
                """,
                [parquet_source],
            ).fetchall()

            archive_ids: dict[str, int] = {}
            archive_insert = """
                INSERT INTO torrent_archives
                    (provider, torrent_name, availability_status)
                VALUES (?, ?, ?)
            """
            source_insert = """
                INSERT INTO source_records (
                    archive_id,
                    zlibrary_id,
                    md5,
                    md5_reported,
                    unavailable,
                    title,
                    author,
                    year,
                    language,
                    extension,
                    filesize
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """

            with sqlite:
                for row in rows:
                    (
                        zlibrary_id,
                        md5,
                        md5_reported,
                        torrent_name,
                        unavailable,
                        title,
                        author,
                        year,
                        language,
                        extension,
                        filesize,
                    ) = row

                    normalized_name = str(torrent_name).strip()
                    if normalized_name not in archive_ids:
                        cursor = sqlite.execute(
                            archive_insert,
                            ("pilimi", normalized_name, "unverified"),
                        )
                        archive_ids[normalized_name] = cursor.lastrowid

                    sqlite.execute(
                        source_insert,
                        (
                            archive_ids[normalized_name],
                            zlibrary_id,
                            md5,
                            md5_reported,
                            unavailable,
                            title,
                            author,
                            year,
                            language,
                            extension,
                            filesize,
                        ),
                    )

            archive_count = sqlite.execute(
                "SELECT COUNT(*) FROM torrent_archives"
            ).fetchone()[0]
            source_count = sqlite.execute(
                "SELECT COUNT(*) FROM source_records"
            ).fetchone()[0]
            integrity = sqlite.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if integrity != "ok":
                raise SystemExit(
                    f"Derived database integrity check failed: {integrity}"
                )
            if archive_count < 1 or source_count < 1:
                raise SystemExit(
                    "Derived database validation failed: no source records were generated."
                )
        finally:
            sqlite.close()
            duck.close()

        print(
            "Derived database validation:",
            f"archives={archive_count}",
            f"source_records={source_count}",
            f"integrity={integrity}",
        )
        if archive_count != EXPECTED_ARCHIVES:
            print(
                f"Discrepancy: expected {EXPECTED_ARCHIVES} archive references, "
                f"found {archive_count}. Investigate the pilimi_torrent field."
            )
        if source_count != EXPECTED_SOURCE_RECORDS:
            print(
                f"Discrepancy: expected {EXPECTED_SOURCE_RECORDS} source records, "
                f"found {source_count}. Investigate Italian filtering."
            )

        temp_database.replace(OUTPUT_PATH)

    print(f"Published derived database: {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
