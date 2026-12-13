from contextlib import asynccontextmanager

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from app.controllers.controller import router as cart_router
from app.db.cart_db import init_db
from app.models.carrito import Movie
from app.services.reco_service import get_recommendations


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Movie Cart API",
    description="API de gestión de carritos y recomendaciones de películas",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cart_router)


@app.post("/recommendations", response_model=list[Movie])
def recommend_movies(
    movies: list[Movie], limit: int = Query(default=7, ge=1, le=20)
):
    return get_recommendations(cart_movies=movies, limit=limit)


@app.get("/")
def health_check():
    return {"status": "ok"}
