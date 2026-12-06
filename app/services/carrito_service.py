from app.db.cart_db import (
    add_item,
    get_cart,
    remove_item,
    replace_cart,
)
from app.models.carrito import Cart, Movie


def update_cart(user_id: int, movies: list[Movie]) -> Cart:
    return replace_cart(user_id, movies)
