import requests
from django.conf import settings


class CartAPIError(Exception):
    pass


def get_recommendations(peliculas, limit=7):
    url = settings.FASTAPI_BASE_URL.rstrip("/") + "/recommendations"

    try:
        response = requests.post(
            url,
            params={"limit": limit},
            json=peliculas,
            timeout=settings.FASTAPI_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        raise CartAPIError("No se pudieron cargar las recomendaciones.") from error
