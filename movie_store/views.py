from django.shortcuts import get_object_or_404, render, redirect
from .models import Pelicula, Director, Genero
from django.http import HttpResponse, HttpResponseBadRequest,JsonResponse

import pycountry
import json

from . import cart_api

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

    try:
        cart = cart_api.get_cart(user_id)
        peliculas = cart.get("movies", [])
    except cart_api.CartAPIError:
        error = "No se pudo cargar el carrito. Inténtalo de nuevo más tarde."

    generos = set()
    for pelicula in peliculas:
        generos.update(pelicula.get("genre", []))

    if generos:
        ids_carrito = [pelicula["movie_id"] for pelicula in peliculas]
        recomendaciones = list(
            Pelicula.objects.filter(generos__genero__in=generos)
            .exclude(id__in=ids_carrito)
            .distinct()
            .order_by("?")[:7]
        )

    context = {
        "carrito": peliculas,
        "recomendaciones": recomendaciones,
        "error": error,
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
    nombre_genero = request.GET.get("genero")
    context = {
        "generos" : generos
    }
    if nombre_genero:
        genero_seleccionado = generos.filter(genero=nombre_genero).first()
        if genero_seleccionado:
            context["genero_seleccionado"] = genero_seleccionado
            context["peliculas"] = genero_seleccionado.pelicula_set.all()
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