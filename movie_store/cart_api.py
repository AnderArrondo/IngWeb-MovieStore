import random

import requests
from django.conf import settings


# no merece implementar, simplemente es pa checkear
class CartAPIError(Exception):
    pass


def get_cart_user_id(request):
    if request.user.is_authenticated:
        return request.user.id

    user_id = request.session.get("cart_user_id")
    if user_id is None:
        user_id = random.randint(1_000_000_000, 2_147_483_647)
        request.session["cart_user_id"] = user_id

    return user_id


def request(method, path, data=None):
    url = settings.FASTAPI_BASE_URL.rstrip("/") + path

    try:
        response = requests.request(
            method,
            url,
            json=data,
            timeout=settings.FASTAPI_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise CartAPIError(
            "No se pudo conectar con el servidor del carrito."
        ) from error

    if not response.content:
        return None

    try:
        return response.json()
    except ValueError as error:
        raise CartAPIError(
            "Respuesta no válida del servidor del carrito."
        ) from error


def get_cart(user_id):
    return request("GET", f"/users/{user_id}/cart/")


def add_item(user_id, movie):
    return request("POST", f"/users/{user_id}/cart/items/", movie)


def remove_item(user_id, movie_id):
    return request("DELETE", f"/users/{user_id}/cart/items/{movie_id}/")


def clear_cart(user_id):
    return request("DELETE", f"/users/{user_id}/cart/")


def get_recommendations(user_id, limit=7):
    return request(
        "GET",
        f"/users/{user_id}/cart/recommendations?limit={limit}",
    )
