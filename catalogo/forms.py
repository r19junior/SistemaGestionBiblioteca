from django import forms
from .models import Autor, Editorial, Categoria, Libro, Ejemplar


class AutorForm(forms.ModelForm):
    class Meta:
        model = Autor
        fields = ['nombre', 'apellido']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Gabriel'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. García Márquez'
            }),
        }


class EditorialForm(forms.ModelForm):
    class Meta:
        model = Editorial
        fields = ['nombre', 'pais']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Editorial Sudamericana'
            }),
            'pais': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Argentina'
            }),
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Novela'
            }),
        }


class LibroForm(forms.ModelForm):
    class Meta:
        model = Libro
        fields = ['titulo', 'isbn', 'autores', 'categorias', 'editorial', 'anio_publicacion', 'descripcion']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Cien años de soledad'
            }),
            'isbn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. 978-84-376-0494-7'
            }),
            'autores': forms.SelectMultiple(attrs={
                'class': 'form-select',
                'size': 6
            }),
            'categorias': forms.SelectMultiple(attrs={
                'class': 'form-select',
                'size': 5
            }),
            'editorial': forms.Select(attrs={
                'class': 'form-select'
            }),
            'anio_publicacion': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. 1967'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Breve sinopsis o descripción del libro...'
            }),
        }


class EjemplarForm(forms.ModelForm):
    class Meta:
        model = Ejemplar
        fields = ['libro', 'codigo', 'estado']
        widgets = {
            'libro': forms.Select(attrs={
                'class': 'form-select'
            }),
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. EJ-0001'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

