from . import cart_api


def cantidad_carrito(request):
    try:
        user_id = cart_api.get_cart_user_id(request)
        cart = cart_api.get_cart(user_id)
        cantidad = len(cart.get("movies", []))
    except cart_api.CartAPIError:
        cantidad = 0

    return {
        "cantidad_carrito": cantidad
    }
