from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

PHOTO_TABLE = "photos"
QUALITY_TABLE = "quality_scores"
RUNS_TABLE = "runs"

CREATE_PHOTO_TABLE = f"""
CREATE TABLE IF NOT EXISTS {PHOTO_TABLE} (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    file_hash TEXT,
    preview_path TEXT,
    width INTEGER,
    height INTEGER,
    status TEXT,
    created_at TEXT NOT NULL
)
"""

CREATE_QUALITY_TABLE = f"""
CREATE TABLE IF NOT EXISTS {QUALITY_TABLE} (
    photo_id INTEGER NOT NULL,
    sharpness_score REAL,
    exposure_score REAL,
    duplicate_group_id INTEGER,
    final_score REAL,
    recommendation TEXT,
    reason TEXT,
    FOREIGN KEY(photo_id) REFERENCES {PHOTO_TABLE}(id)
)
"""

CREATE_RUNS_TABLE = f"""
CREATE TABLE IF NOT EXISTS {RUNS_TABLE} (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    command TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL
)
"""


def get_connection(db_path: Path) -> sqlite3.Connection:
    return sqlite3.connect(db_path)


def initialize_database(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = get_connection(db_path)
    try:
        cursor = connection.cursor()
        cursor.execute(CREATE_PHOTO_TABLE)
        cursor.execute(CREATE_QUALITY_TABLE)
        cursor.execute(CREATE_RUNS_TABLE)
        # Ensure preview_path column exists for migration-safe updates
        cursor.execute(f"PRAGMA table_info({PHOTO_TABLE})")
        cols = [r[1] for r in cursor.fetchall()]
        if "preview_path" not in cols:
            try:
                cursor.execute(f"ALTER TABLE {PHOTO_TABLE} ADD COLUMN preview_path TEXT")
            except Exception:
                # If ALTER fails for any reason, continue; table still usable without preview
                pass
        connection.commit()
    finally:
        connection.close()


def insert_photo(
    connection: sqlite3.Connection,
    file_path: str,
    file_name: str,
    created_at: str,
    file_hash: Optional[str] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    status: Optional[str] = None,
) -> int:
    cursor = connection.cursor()
    cursor.execute(
        f"INSERT INTO {PHOTO_TABLE} (file_path, file_name, file_hash, preview_path, width, height, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (file_path, file_name, file_hash, None, width, height, status, created_at),
    )
    connection.commit()
    return cursor.lastrowid


def update_photo(
    connection: sqlite3.Connection,
    file_path: str,
    file_name: str,
    created_at: str,
    file_hash: Optional[str] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    status: Optional[str] = None,
) -> None:
    cursor = connection.cursor()
    cursor.execute(
        f"UPDATE {PHOTO_TABLE} SET file_name = ?, file_hash = ?, preview_path = ?, width = ?, height = ?, status = ?, created_at = ? WHERE file_path = ?",
        (file_name, file_hash, None, width, height, status, created_at, file_path),
    )
    connection.commit()


def upsert_photo(
    connection: sqlite3.Connection,
    file_path: str,
    file_name: str,
    created_at: str,
    file_hash: Optional[str] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    status: Optional[str] = None,
    preview_path: Optional[str] = None,
) -> int:
    cursor = connection.cursor()
    cursor.execute(
        f"SELECT id FROM {PHOTO_TABLE} WHERE file_path = ?",
        (file_path,),
    )
    row = cursor.fetchone()
    if row:
        # Update with preview if provided
        cursor.execute(
            f"UPDATE {PHOTO_TABLE} SET file_name = ?, file_hash = ?, preview_path = ?, width = ?, height = ?, status = ?, created_at = ? WHERE file_path = ?",
            (file_name, file_hash, preview_path, width, height, status, created_at, file_path),
        )
        connection.commit()
        return row[0]
    cursor.execute(
        f"INSERT INTO {PHOTO_TABLE} (file_path, file_name, file_hash, preview_path, width, height, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (file_path, file_name, file_hash, preview_path, width, height, status, created_at),
    )
    connection.commit()
    return cursor.lastrowid
