from .models import Pelicula


def cantidad_carrito(request):
    cantidad = 0
    if request.user.is_authenticated:
        cantidad = Pelicula.objects.filter(carrito__usuario=request.user).count()

    return {
        "cantidad_carrito": cantidad
    }
