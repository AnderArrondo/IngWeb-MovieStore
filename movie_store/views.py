import json
import random

import pycountry
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import override
from django.views.decorators.http import require_POST

from . import cart_api
from .models import Carrito, Director, Genero, Pelicula


def formatear_euros(centavos):
    return f"{centavos / 100:.2f}".replace(".", ",") + " €"


def home(request):
    latest = Pelicula.objects \
        .order_by('-anno')[:8]

    context = {
        "latest_movies": latest
    }

    return render(request, 'index.html', context)


@override("es")
def acceso(request):
    registro = request.GET.get("registro") == "1"
    siguiente = request.GET.get("next", "")
    if not siguiente.startswith("/") or not url_has_allowed_host_and_scheme(
        siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        siguiente = ""

    if request.user.is_authenticated:
        return redirect(siguiente or "home")

    datos = request.POST if request.method == "POST" else None
    if registro:
        formulario = UserCreationForm(datos)
    else:
        formulario = AuthenticationForm(request, datos)

    if request.method == "POST" and formulario.is_valid():
        usuario = formulario.save() if registro else formulario.get_user()
        login(request, usuario)
        return redirect(siguiente or "home")

    return render(request, "login.html", {
        "formulario": formulario,
        "registro": registro,
        "siguiente": siguiente,
    })


@login_required
def carrito(request):
    carrito_usuario, _ = Carrito.objects.get_or_create(usuario=request.user)
    peliculas = []
    recomendaciones = []
    total_centavos = 0

    for pelicula in carrito_usuario.peliculas.order_by("id").prefetch_related("generos"):
        precio_centavos = random.Random(pelicula.pk).randint(499, 2499)
        peliculas.append({
            "movie_id": pelicula.pk,
            "title": pelicula.nombre,
            "genre": [genero.genero for genero in pelicula.generos.all()],
            "year": pelicula.anno,
            "poster": pelicula.poster,
            "precio": precio_centavos / 100,
            "precio_texto": formatear_euros(precio_centavos),
        })
        total_centavos += precio_centavos

    if peliculas:
        try:
            recomendaciones = cart_api.get_recommendations(peliculas, limit=7)
        except cart_api.CartAPIError:
            pass

    context = {
        "carrito": peliculas,
        "recomendaciones": recomendaciones,
        "total": total_centavos / 100,
        "total_texto": formatear_euros(total_centavos),
    }
    return render(request, "carrito.html", context)


@login_required(redirect_field_name=None)
@require_POST
def anadir_al_carrito(request, id_pelicula):
    pelicula = get_object_or_404(Pelicula, pk=id_pelicula)
    carrito_usuario, _ = Carrito.objects.get_or_create(usuario=request.user)
    carrito_usuario.peliculas.add(pelicula)
    return redirect("carrito")


@login_required(redirect_field_name=None)
@require_POST
def quitar_del_carrito(request, id_pelicula):
    carrito_usuario, _ = Carrito.objects.get_or_create(usuario=request.user)
    carrito_usuario.peliculas.remove(id_pelicula)
    return redirect("carrito")


@login_required(redirect_field_name=None)
@require_POST
def comprar(request):
    carrito_usuario, _ = Carrito.objects.get_or_create(usuario=request.user)
    carrito_usuario.peliculas.clear()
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
