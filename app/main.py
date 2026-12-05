from fastapi import FastAPI
from app.controllers.controller import router as cart_router

app = FastAPI(
    title="Movie Cart API",
    description="API de gestión de carritos y recomendaciones de películas",
    version="1.0.0"
)

app.include_router(cart_router)


@app.get("/")
def health_check():
    return {"status": "ok"}