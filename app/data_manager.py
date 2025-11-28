import sqlite3
from typing import Any, Dict, List, Optional


class DataManager:
    def __init__(self, db_path: str = 'moviweb.db') -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                PRAGMA foreign_keys = ON;
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    year TEXT,
                    imdb_id TEXT,
                    poster TEXT,
                    plot TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );
                """
            )
            conn.commit()

    # Users
    def list_users(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id, name, created_at FROM users ORDER BY name ASC").fetchall()
            return [dict(r) for r in rows]

    def create_user(self, name: str) -> int:
        with self._connect() as conn:
            cur = conn.execute("INSERT INTO users(name) VALUES (?)", (name,))
            conn.commit()
            return int(cur.lastrowid)

    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute("SELECT id, name, created_at FROM users WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    # Movies
    def list_movies_for_user(self, user_id: int) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, user_id, title, year, imdb_id, poster, plot, created_at
                FROM movies
                WHERE user_id = ?
                ORDER BY created_at DESC, id DESC
                """,
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_movie(self, user_id: int, movie_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, user_id, title, year, imdb_id, poster, plot, created_at FROM movies WHERE id = ? AND user_id = ?",
                (movie_id, user_id),
            ).fetchone()
            return dict(row) if row else None

    def add_movie(
        self,
        user_id: int,
        title: str,
        year: Optional[str] = None,
        imdb_id: Optional[str] = None,
        poster: Optional[str] = None,
        plot: Optional[str] = None,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO movies(user_id, title, year, imdb_id, poster, plot)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, title, year, imdb_id, poster, plot),
            )
            conn.commit()
            return int(cur.lastrowid)

    def update_movie(
        self,
        user_id: int,
        movie_id: int,
        *,
        title: str,
        year: Optional[str],
        imdb_id: Optional[str],
        poster: Optional[str],
        plot: Optional[str],
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE movies
                SET title = ?, year = ?, imdb_id = ?, poster = ?, plot = ?
                WHERE id = ? AND user_id = ?
                """,
                (title, year, imdb_id, poster, plot, movie_id, user_id),
            )
            conn.commit()

    def delete_movie(self, user_id: int, movie_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM movies WHERE id = ? AND user_id = ?", (movie_id, user_id))
            conn.commit()

