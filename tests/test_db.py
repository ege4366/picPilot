import sqlite3
from pathlib import Path
from datetime import datetime

from photoai.infra.db import get_connection, initialize_database, insert_photo


def test_database_initialization_creates_tables(tmp_path: Path) -> None:
    db_path = tmp_path / "project.sqlite"
    initialize_database(db_path)

    assert db_path.is_file()

    with get_connection(db_path) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {row[0] for row in cursor.fetchall()}

    assert "photos" in tables
    assert "quality_scores" in tables
    assert "runs" in tables


def test_insert_photo_row(tmp_path: Path) -> None:
    db_path = tmp_path / "project.sqlite"
    initialize_database(db_path)

    created_at = datetime.utcnow().isoformat()
    with get_connection(db_path) as connection:
        photo_id = insert_photo(
            connection,
            file_path="input/sample.jpg",
            file_name="sample.jpg",
            file_hash="abcdef12345",
            width=1024,
            height=768,
            status="new",
            created_at=created_at,
        )

        cursor = connection.cursor()
        cursor.execute("SELECT file_path, file_name, file_hash, width, height, status, created_at FROM photos WHERE id = ?", (photo_id,))
        row = cursor.fetchone()

    assert row == (
        "input/sample.jpg",
        "sample.jpg",
        "abcdef12345",
        1024,
        768,
        "new",
        created_at,
    )
