from app.models.carrito import Movie


MOVIE_CATALOG = [
    Movie(
        movie_id=1,
        title="Interstellar",
        genre=["Sci-Fi", "Drama"],
        year=2014,
        rating=8.7
    ),
    Movie(
        movie_id=2,
        title="Inception",
        genre=["Sci-Fi", "Action"],
        year=2010,
        rating=8.8
    ),
    Movie(
        movie_id=3,
        title="The Dark Knight",
        genre=["Action", "Crime"],
        year=2008,
        rating=9.0
    ),
    Movie(
        movie_id=4,
        title="The Matrix",
        genre=["Sci-Fi", "Action"],
        year=1999,
        rating=8.7
    ),
    Movie(
        movie_id=5,
        title="Forrest Gump",
        genre=["Drama", "Romance"],
        year=1994,
        rating=8.8
    ),
]


def get_recommendations(
    cart_movies: list[Movie],
    limit: int = 5
) -> list[Movie]:

    if not cart_movies:
        return []

    cart_ids = {movie.movie_id for movie in cart_movies}

    user_genres = {
        genre
        for movie in cart_movies
        for genre in movie.genre
    }

    recommendations = []

    for movie in MOVIE_CATALOG:

        if movie.movie_id in cart_ids:
            continue

        if set(movie.genre) & user_genres:
            recommendations.append(movie)

    recommendations.sort(
        key=lambda movie: movie.rating or 0,
        reverse=True
    )

    return recommendations[:limit]