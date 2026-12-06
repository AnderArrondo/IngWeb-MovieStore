from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path

from app.models.carrito import Movie

DB_PATH = Path(
    os.getenv(
        "MOVIE_DB_PATH",
        str(Path(__file__).resolve().parents[2] / "db.sqlite3"),
    )
)


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def row_to_movie(row: sqlite3.Row) -> Movie:
    genre = row["genres"]

    return Movie(
        movie_id=row["movie_id"],
        title=row["title"],
        genre=genre.split("|") if genre else [],
        year=row["year"],
        rating=None,
        poster=row["poster"],
    )


def find_similar_movies(
    genres: list[str],
    excluded_ids: list[int],
    limit: int,
) -> list[Movie]:
    if not genres or limit <= 0 or not DB_PATH.exists():
        return []

    genre_placeholders = ", ".join("?" for _ in genres)
    excluded_clause = ""
    params: list[object] = [*genres]

    if excluded_ids:
        id_placeholders = ", ".join("?" for _ in excluded_ids)
        excluded_clause = f"AND p.id NOT IN ({id_placeholders})"
        params.extend(excluded_ids)

    params.append(limit)

    query = f"""
        SELECT
            p.id AS movie_id,
            p.nombre AS title,
            p.anno AS year,
            p.poster AS poster,
            GROUP_CONCAT(g.genero, '|') AS genres
        FROM movie_store_pelicula AS p
        JOIN movie_store_pelicula_generos AS pg
            ON pg.pelicula_id = p.id
        JOIN movie_store_genero AS g
            ON g.id = pg.genero_id
        WHERE EXISTS (
            SELECT 1
            FROM movie_store_pelicula_generos AS matching_pg
            JOIN movie_store_genero AS matching_g
                ON matching_g.id = matching_pg.genero_id
            WHERE matching_pg.pelicula_id = p.id
              AND matching_g.genero IN ({genre_placeholders})
        )
        {excluded_clause}
        GROUP BY p.id, p.nombre, p.anno, p.poster
        ORDER BY RANDOM()
        LIMIT ?
    """

    with closing(connect()) as conn:
        rows = conn.execute(query, params).fetchall()

    return [row_to_movie(row) for row in rows]
