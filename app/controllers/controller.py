from fastapi import APIRouter, Query

from app.db.cart_db import (
    add_item,
    clear_cart,
    get_cart,
    remove_item,
    replace_cart,
)
from app.models.carrito import (
    Cart,
    CartUpdate,
    Movie,
    RecommendationResponse,
)
from app.services.reco_service import get_recommendations


router = APIRouter(
    prefix="/users/{user_id}/cart",
    tags=["Cart"],
)


@router.get("/", response_model=Cart)
def retrieve_cart(user_id: int):
    return get_cart(user_id)


@router.put("/", response_model=Cart)
def update_user_cart(user_id: int, cart_data: CartUpdate):
    return replace_cart(user_id=user_id, movies=cart_data.movies)


@router.post("/items/", response_model=Cart)
def add_cart_item(user_id: int, movie: Movie):
    return add_item(user_id=user_id, movie=movie)


@router.delete("/items/{movie_id}/", response_model=Cart)
def delete_cart_item(user_id: int, movie_id: int):
    return remove_item(user_id=user_id, movie_id=movie_id)


@router.delete("/", response_model=Cart)
def clear_user_cart(user_id: int):
    return clear_cart(user_id)


@router.get("/recommendations", response_model=RecommendationResponse)
def retrieve_recommendations(
    user_id: int,
    limit: int = Query(default=5, ge=1, le=20),
):
    cart = get_cart(user_id)

    if not cart.movies:
        return RecommendationResponse(user_id=user_id, recommendations=[])

    recommendations = get_recommendations(
        cart_movies=cart.movies,
        limit=limit,
    )

    return RecommendationResponse(
        user_id=user_id,
        recommendations=recommendations,
    )
