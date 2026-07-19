from django.shortcuts import render
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from .models import Autor, Editorial, Categoria, Libro, Ejemplar
from .forms import AutorForm, EditorialForm, CategoriaForm, LibroForm, EjemplarForm
from django.contrib.auth.models import User
from prestamos.models import Prestamo, Multa
from usuarios.mixins import PersonalAutorizadoMixin


def inicio_view(request):
    context = {
        'total_autores': Autor.objects.count(),
        'total_editoriales': Editorial.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_libros': Libro.objects.count(),
        'total_ejemplares': Ejemplar.objects.count(),
        'total_usuarios': User.objects.count(),
        'total_prestamos_activos': Prestamo.objects.filter(estado='activo').count(),
        'total_multas_pendientes': Multa.objects.filter(pagada=False).count(),
    }
    return render(request, 'inicio.html', context)


# ==================== CRUD AUTORES ====================
class AutorListView(ListView):
    model = Autor
    template_name = 'catalogo/autor_list.html'
    context_object_name = 'autores'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Autor.objects.filter(nombre__icontains=query) | Autor.objects.filter(apellido__icontains=query)
        return Autor.objects.all()


class AutorCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Autor
    form_class = AutorForm
    template_name = 'catalogo/autor_form.html'
    success_url = reverse_lazy('autor_list')
    success_message = "Autor registrado exitosamente."


class AutorUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, UpdateView):
    model = Autor
    form_class = AutorForm
    template_name = 'catalogo/autor_form.html'
    success_url = reverse_lazy('autor_list')
    success_message = "Autor actualizado exitosamente."


class AutorDeleteView(PersonalAutorizadoMixin, DeleteView):
    model = Autor
    template_name = 'catalogo/autor_confirm_delete.html'
    success_url = reverse_lazy('autor_list')

    def form_valid(self, form):
        messages.success(self.request, "Autor eliminado exitosamente.")
        return super().form_valid(form)


# ==================== CRUD EDITORIALES ====================
class EditorialListView(ListView):
    model = Editorial
    template_name = 'catalogo/editorial_list.html'
    context_object_name = 'editoriales'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Editorial.objects.filter(nombre__icontains=query) | Editorial.objects.filter(pais__icontains=query)
        return Editorial.objects.all()


class EditorialCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Editorial
    form_class = EditorialForm
    template_name = 'catalogo/editorial_form.html'
    success_url = reverse_lazy('editorial_list')
    success_message = "Editorial registrada exitosamente."


class EditorialUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, UpdateView):
    model = Editorial
    form_class = EditorialForm
    template_name = 'catalogo/editorial_form.html'
    success_url = reverse_lazy('editorial_list')
    success_message = "Editorial actualizada exitosamente."


class EditorialDeleteView(PersonalAutorizadoMixin, DeleteView):
    model = Editorial
    template_name = 'catalogo/editorial_confirm_delete.html'
    success_url = reverse_lazy('editorial_list')

    def form_valid(self, form):
        messages.success(self.request, "Editorial eliminada exitosamente.")
        return super().form_valid(form)


# ==================== CRUD CATEGORÍAS ====================
class CategoriaListView(ListView):
    model = Categoria
    template_name = 'catalogo/categoria_list.html'
    context_object_name = 'categorias'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Categoria.objects.filter(nombre__icontains=query)
        return Categoria.objects.all()


class CategoriaCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'catalogo/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    success_message = "Categoría registrada exitosamente."


class CategoriaUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'catalogo/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    success_message = "Categoría actualizada exitosamente."


class CategoriaDeleteView(PersonalAutorizadoMixin, DeleteView):
    model = Categoria
    template_name = 'catalogo/categoria_confirm_delete.html'
    success_url = reverse_lazy('categoria_list')

    def form_valid(self, form):
        messages.success(self.request, "Categoría eliminada exitosamente.")
        return super().form_valid(form)


# ==================== CRUD LIBROS ====================
class LibroListView(ListView):
    model = Libro
    template_name = 'catalogo/libro_list.html'
    context_object_name = 'libros'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Libro.objects.filter(titulo__icontains=query) | Libro.objects.filter(isbn__icontains=query)
        return Libro.objects.all().select_related('editorial').prefetch_related('autores', 'categorias')


class LibroDetailView(DetailView):
    model = Libro
    template_name = 'catalogo/libro_detail.html'
    context_object_name = 'libro'


class LibroCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Libro
    form_class = LibroForm
    template_name = 'catalogo/libro_form.html'
    success_url = reverse_lazy('libro_list')
    success_message = "Libro registrado exitosamente."


class LibroUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, UpdateView):
    model = Libro
    form_class = LibroForm
    template_name = 'catalogo/libro_form.html'
    success_url = reverse_lazy('libro_list')
    success_message = "Libro actualizado exitosamente."


class LibroDeleteView(PersonalAutorizadoMixin, DeleteView):
    model = Libro
    template_name = 'catalogo/libro_confirm_delete.html'
    success_url = reverse_lazy('libro_list')

    def form_valid(self, form):
        messages.success(self.request, "Libro eliminado exitosamente.")
        return super().form_valid(form)


# ==================== CRUD EJEMPLARES ====================
class EjemplarListView(ListView):
    model = Ejemplar
    template_name = 'catalogo/ejemplar_list.html'
    context_object_name = 'ejemplares'
    paginate_by = 15

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Ejemplar.objects.filter(codigo__icontains=query) | Ejemplar.objects.filter(libro__titulo__icontains=query)
        return Ejemplar.objects.all().select_related('libro')


class EjemplarCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Ejemplar
    form_class = EjemplarForm
    template_name = 'catalogo/ejemplar_form.html'
    success_url = reverse_lazy('ejemplar_list')
    success_message = "Ejemplar registrado exitosamente."

    def get_initial(self):
        initial = super().get_initial()
        libro_id = self.request.GET.get('libro')
        if libro_id:
            initial['libro'] = libro_id
        return initial


class EjemplarUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, UpdateView):
    model = Ejemplar
    form_class = EjemplarForm
    template_name = 'catalogo/ejemplar_form.html'
    success_url = reverse_lazy('ejemplar_list')
    success_message = "Ejemplar actualizado exitosamente."


class EjemplarDeleteView(PersonalAutorizadoMixin, DeleteView):
    model = Ejemplar
    template_name = 'catalogo/ejemplar_confirm_delete.html'
    success_url = reverse_lazy('ejemplar_list')

    def form_valid(self, form):
        messages.success(self.request, "Ejemplar eliminado exitosamente.")
        return super().form_valid(form)


