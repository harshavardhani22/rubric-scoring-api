"""Small SQLite persistence layer for rubric submissions."""

import sqlite3
from pathlib import Path
from typing import Any


def init_db(database_path: str) -> None:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                scores_json TEXT NOT NULL,
                total_score INTEGER NOT NULL,
                max_score INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def create_submission(database_path: str, student_name: str, scores_json: str,
                      total_score: int, max_score: int, created_at: str) -> int:
    with sqlite3.connect(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO submissions
            (student_name, scores_json, total_score, max_score, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_name, scores_json, total_score, max_score, created_at),
        )
        connection.commit()
        return int(cursor.lastrowid)


def get_submission(database_path: str, submission_id: int) -> dict[str, Any] | None:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        row = connection.execute(
            "SELECT * FROM submissions WHERE id = ?", (submission_id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        connection.close()
