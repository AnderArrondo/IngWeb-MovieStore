from django.shortcuts import get_object_or_404, render, redirect
from .models import Pelicula, Director, Genero
from django.http import HttpResponse, HttpResponseBadRequest,JsonResponse

import pycountry
import json
import random

from . import cart_api


def formatear_euros(centavos):
    return f"{centavos / 100:.2f}".replace(".", ",") + " €"


def home(request):
    latest = Pelicula.objects \
        .order_by('-anno')[:8]

    context = {
        "latest_movies": latest
    }

    return render(request, 'index.html', context)

def carrito(request):
    user_id = cart_api.get_cart_user_id(request)
    error = None
    peliculas = []
    recomendaciones = []
    total_centavos = 0

    try:
        cart = cart_api.get_cart(user_id)
        peliculas = cart.get("movies", [])
    except cart_api.CartAPIError:
        error = "No se pudo cargar el carrito. Int�ntalo de nuevo m�s tarde."

    for pelicula in peliculas:
        precio_centavos = random.Random(pelicula["movie_id"]).randint(499, 2499)
        pelicula["precio"] = precio_centavos / 100
        pelicula["precio_texto"] = formatear_euros(precio_centavos)
        total_centavos += precio_centavos

    if peliculas:
        try:
            response = cart_api.get_recommendations(user_id, limit=7)
            recomendaciones = response.get("recommendations", [])
        except cart_api.CartAPIError:
            recomendaciones = []

    context = {
        "carrito": peliculas,
        "recomendaciones": recomendaciones,
        "error": error,
        "total": total_centavos / 100,
        "total_texto": formatear_euros(total_centavos),
    }
    return render(request, "carrito.html", context)


def anadir_al_carrito(request, id_pelicula):
    if request.method == "POST":
        pelicula = get_object_or_404(Pelicula, pk=id_pelicula)
        movie = {
            "movie_id": pelicula.id,
            "title": pelicula.nombre,
            "genre": list(pelicula.generos.values_list("genero", flat=True)),
            "year": pelicula.anno,
            "rating": None,
            "poster": pelicula.poster,
        }

        try:
            cart_api.add_item(cart_api.get_cart_user_id(request), movie)
        except cart_api.CartAPIError:
            pass

    return redirect("carrito")


def quitar_del_carrito(request, id_pelicula):
    if request.method == "POST":
        try:
            cart_api.remove_item(
                cart_api.get_cart_user_id(request),
                id_pelicula,
            )
        except cart_api.CartAPIError:
            pass

    return redirect("carrito")


def comprar(request):
    if request.method == "POST":
        try:
            cart_api.clear_cart(cart_api.get_cart_user_id(request))
        except cart_api.CartAPIError:
            pass

    return JsonResponse({"ok": True})


def get_peliculas(request):
    peliculas = Pelicula.objects.all()
    context={"peliculas":peliculas}
    return render(request, 'peliculas.html',context)

def detalle_pelicula(request, id_pelicula: int):
    pelicula = Pelicula.objects.get(pk = id_pelicula)
    context = {"pelicula" : pelicula}
    return render(request, 'detalle_pelicula.html', context)


def lista_generos(request):
    generos = Genero.objects.all()
    nombre_genero = request.GET.getlist("genero")
    context = {
        "generos" : generos, "generos_seleccionados": nombre_genero,
    }
    if nombre_genero:
        peliculasEncontradas = []
        for genero in nombre_genero:
            genero_obj = generos.filter(genero=genero).first()
            if genero_obj:
                for pelicula in genero_obj.pelicula_set.all():
                    if pelicula not in peliculasEncontradas:
                        peliculasEncontradas.append(pelicula)
        context["peliculas"] = peliculasEncontradas
    return render(request, 'generos.html', context)


def lista_directores(request):
    directores = Director.objects.all()
    context = {
        "directores" : directores
    }
    return render(request, 'directores.html', context)

def director_detalle(request, id_director):
    director = Director.objects.get(id=id_director)
    peliculas = Pelicula.objects.filter(director=director)
    context = {
        "director": director,
        "peliculas": peliculas
    }
    return render(request, 'director_detalles.html', context)

def anadir(request):
    paises = [pais.name for pais in pycountry.countries]
    paises.sort()#ordenar

    context={
        "paises": paises,
        "directores":Director.objects.all()
    }
    # print(paises)
    # print(Director.objects.all())
    return render(request,'anadir.html',context)


def anadir_director(request):
    if request.method == "POST":
        datos=json.loads(request.body)
        director = Director.objects.create(
                nombre=datos.get("nombre"),
                apellido=datos.get("apellido"),
                nacimiento=datos.get("anno"),
                pais=datos.get("pais"),
            )
        director.save()

    return JsonResponse({"ok": True, "id": director.id})

def anadir_pelicula(request):
    if request.method == "POST":
        datos=json.loads(request.body)
        peli = Pelicula.objects.create(
                nombre=datos.get("nombre"),
                poster=datos.get("poster"),
                anno=datos.get("anno"),
            )
        peli.save()

    peli.director.add(datos.get("id_dir"))
    return JsonResponse({"ok": True, "id": peli.id})