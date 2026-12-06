from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.models.carrito import Cart, Movie

DB_PATH = Path(
    os.getenv(
        "CART_DB_PATH",
        str(Path(__file__).resolve().parents[2] / "cart.sqlite3"),
    )
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS carts (
    user_id    INTEGER PRIMARY KEY,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cart_items (
    user_id   INTEGER NOT NULL,
    movie_id  INTEGER NOT NULL,
    title     TEXT NOT NULL,
    genre     TEXT NOT NULL,
    year      INTEGER,
    rating    REAL,
    poster    TEXT,
    added_at  TEXT NOT NULL,
    PRIMARY KEY (user_id, movie_id),
    FOREIGN KEY (user_id) REFERENCES carts(user_id) ON DELETE CASCADE
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connection() as conn:
        conn.executescript(_SCHEMA)
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(cart_items)")
        }
        if "quantity" in columns:
            conn.execute("ALTER TABLE cart_items DROP COLUMN quantity")


def touch_cart(conn: sqlite3.Connection, user_id: int, now: str) -> None:
    conn.execute(
        """
        INSERT INTO carts (user_id, updated_at)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET updated_at = excluded.updated_at
        """,
        (user_id, now),
    )


def genre_json(movie: Movie) -> str:
    return json.dumps(list(movie.genre), ensure_ascii=False)


def movie_poster(movie: Movie) -> str | None:
    return getattr(movie, "poster", None)


def movie_row(movie: Movie) -> tuple[object, ...]:
    return (
        movie.movie_id,
        movie.title,
        genre_json(movie),
        movie.year,
        movie.rating,
        movie_poster(movie),
    )


def row_to_movie(row: sqlite3.Row) -> Movie:
    try:
        genre = json.loads(row["genre"]) if row["genre"] else []
    except (TypeError, json.JSONDecodeError):
        genre = []

    return Movie(
        movie_id=row["movie_id"],
        title=row["title"],
        genre=genre,
        year=row["year"],
        rating=row["rating"],
        poster=row["poster"],
    )


def get_cart(user_id: int) -> Cart:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT movie_id, title, genre, year, rating, poster
            FROM cart_items
            WHERE user_id = ?
            ORDER BY added_at, movie_id
            """,
            (user_id,),
        ).fetchall()

    return Cart(
        user_id=user_id,
        movies=[row_to_movie(row) for row in rows],
    )


def add_item(user_id: int, movie: Movie) -> Cart:
    timestamp = now()

    with connection() as conn:
        touch_cart(conn, user_id, timestamp)
        conn.execute(
            """
            INSERT INTO cart_items (
                user_id, movie_id, title, genre, year,
                rating, poster, added_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, movie_id) DO NOTHING
            """,
            (user_id, *movie_row(movie), timestamp),
        )

    return get_cart(user_id)


def remove_item(user_id: int, movie_id: int) -> Cart:
    timestamp = now()

    with connection() as conn:
        touch_cart(conn, user_id, timestamp)
        conn.execute(
            "DELETE FROM cart_items WHERE user_id = ? AND movie_id = ?",
            (user_id, movie_id),
        )

    return get_cart(user_id)


def clear_cart(user_id: int) -> Cart:
    timestamp = now()

    with connection() as conn:
        touch_cart(conn, user_id, timestamp)
        conn.execute(
            "DELETE FROM cart_items WHERE user_id = ?",
            (user_id,),
        )

    return get_cart(user_id)


def get_cart_count(user_id: int) -> int:
    with connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM cart_items WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    return int(row["total"]) if row else 0
