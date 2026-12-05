from fastapi import APIRouter, HTTPException, Query

from app.models.carrito import (
    Cart,
    CartUpdate,
    RecommendationResponse
)

from app.services.carrito_service import (
    get_cart,
    update_cart
)

from app.services.reco_service import (
    get_recommendations
)


router = APIRouter(
    prefix="/users/{user_id}/cart",
    tags=["Cart"]
)


@router.get("/", response_model=Cart)
def retrieve_cart(user_id: int):

    return get_cart(user_id)


@router.put("/", response_model=Cart)
def update_user_cart(
    user_id: int,
    cart_data: CartUpdate
):

    return update_cart(
        user_id=user_id,
        movies=cart_data.movies
    )


@router.get(
    "/recommendations",
    response_model=RecommendationResponse
)
def retrieve_recommendations(
    user_id: int,
    limit: int = Query(default=5, ge=1, le=20)
):

    cart = get_cart(user_id)

    if not cart.movies:
        return RecommendationResponse(
            user_id=user_id,
            recommendations=[]
        )

    recommendations = get_recommendations(
        cart_movies=cart.movies,
        limit=limit
    )

    return RecommendationResponse(
        user_id=user_id,
        recommendations=recommendations
    )