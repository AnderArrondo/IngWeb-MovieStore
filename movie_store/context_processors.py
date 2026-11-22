
def cantidad_carrito(request):
    carrito = request.session.get('carrito', {})

    cantidad = sum(carrito.values())

    return {
        'cantidad_carrito': cantidad
    }
