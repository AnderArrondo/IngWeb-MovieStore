from app.models.carrito import Cart, Movie

carts_db: dict[int, Cart] = {}


def get_cart(user_id: int) -> Cart:
    if user_id not in carts_db:
        return Cart(user_id=user_id, movies=[])

    return carts_db[user_id]


def update_cart(user_id: int, movies: list[Movie]) -> Cart:
    cart = Cart(
        user_id=user_id,
        movies=movies
    )

    carts_db[user_id] = cart

    return cart