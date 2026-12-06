from app.db.movie_db import find_similar_movies
from app.models.carrito import Movie


def get_recommendations(
    cart_movies: list[Movie],
    limit: int = 5,
) -> list[Movie]:
    if not cart_movies or limit <= 0:
        return []

    genres = sorted(
        {
            genre
            for movie in cart_movies
            for genre in movie.genre
            if genre
        }
    )
    if not genres:
        return []

    excluded_ids = sorted({movie.movie_id for movie in cart_movies})

    return find_similar_movies(
        genres=genres,
        excluded_ids=excluded_ids,
        limit=limit,
    )
