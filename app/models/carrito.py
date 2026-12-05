from pydantic import BaseModel, Field
from typing import List, Optional


class Movie(BaseModel):
    movie_id: int
    title: str
    genre: List[str]
    year: Optional[int] = None
    rating: Optional[float] = None
    poster: Optional[str] = None


class Cart(BaseModel):
    user_id: int
    movies: List[Movie] = Field(default_factory=list)


class CartUpdate(BaseModel):
    movies: List[Movie]


class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: List[Movie]