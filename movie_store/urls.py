from django.urls import path
from . import views

urlpatterns = [

    # homepage + carrito
    path("", views.home, name="home"),
    path("carrito/", views.carrito, name="carrito"),

    # pelis
    path('peliculas/', views.get_peliculas, name='peliculas'),
    path('peliculas/<int:id_pelicula>/', views.detalle_pelicula, name ='detalle_pelicula'),

    # generos
    path("generos/", views.lista_generos, name="generos"),

    # directores
    path("directores/", views.lista_directores, name="directores"),
    path("directores/<int:id_director>/", views.director_detalle, name="director_detalles"),
    path("anadir/",views.anadir,name="anadir"),
    path("anadir/director/",views.anadir_director),
    path("anadir/pelicula/",views.anadir_pelicula)

]