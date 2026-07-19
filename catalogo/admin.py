from django.contrib import admin
from .models import Autor, Editorial, Categoria, Libro, Ejemplar


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ("apellido", "nombre")
    search_fields = ("nombre", "apellido")
    ordering = ("apellido", "nombre")


@admin.register(Editorial)
class EditorialAdmin(admin.ModelAdmin):
    list_display = ("nombre", "pais")
    search_fields = ("nombre", "pais")


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


class EjemplarInline(admin.TabularInline):
    model = Ejemplar
    extra = 1


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "isbn", "editorial", "anio_publicacion")
    search_fields = ("titulo", "isbn")
    list_filter = ("editorial", "categorias", "anio_publicacion")
    filter_horizontal = ("autores", "categorias")
    inlines = [EjemplarInline]


@admin.register(Ejemplar)
class EjemplarAdmin(admin.ModelAdmin):
    list_display = ("codigo", "libro", "estado")
    search_fields = ("codigo", "libro__titulo", "libro__isbn")
    list_filter = ("estado",)

