from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, FormView, DeleteView
from django.views import View
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Perfil
from .forms import UsuarioCreateForm, UsuarioUpdateForm
from .mixins import PersonalAutorizadoMixin, AdminRequiredMixin


class UsuarioListView(PersonalAutorizadoMixin, ListView):
    model = User
    template_name = 'usuarios/usuario_list.html'
    context_object_name = 'usuarios'
    paginate_by = 10

    def get_queryset(self):
        queryset = User.objects.select_related('perfil').order_by('last_name', 'first_name', 'username')
        q = self.request.GET.get('q')
        rol = self.request.GET.get('rol')
        if q:
            queryset = queryset.filter(
                Q(username__icontains=q) |
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(email__icontains=q) |
                Q(perfil__dni__icontains=q)
            ).distinct()
        if rol:
            queryset = queryset.filter(perfil__rol=rol)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['roles'] = Perfil.ROLES
        return context


class UsuarioDetailView(DetailView):
    model = User
    template_name = 'usuarios/usuario_detail.html'
    context_object_name = 'usuario'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        usuario = self.get_object()
        context['prestamos'] = usuario.prestamos.select_related('ejemplar__libro').order_by('-fecha_prestamo')
        return context


class UsuarioCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, FormView):
    template_name = 'usuarios/usuario_form.html'
    form_class = UsuarioCreateForm
    success_url = reverse_lazy('usuario_list')
    success_message = "¡Usuario creado exitosamente en el sistema!"

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


class UsuarioUpdateView(PersonalAutorizadoMixin, SuccessMessageMixin, FormView):
    template_name = 'usuarios/usuario_form.html'
    form_class = UsuarioUpdateForm
    success_url = reverse_lazy('usuario_list')
    success_message = "¡Datos del usuario actualizados exitosamente!"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user_id = self.kwargs.get('pk')
        kwargs['instance'] = get_object_or_404(User, pk=user_id)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id = self.kwargs.get('pk')
        context['object'] = get_object_or_404(User, pk=user_id)
        return context

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


class UsuarioDeleteView(AdminRequiredMixin, SuccessMessageMixin, DeleteView):
    model = User
    template_name = 'usuarios/usuario_confirm_delete.html'
    success_url = reverse_lazy('usuario_list')
    success_message = "Usuario eliminado exitosamente del sistema."

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.prestamos.filter(estado='activo').exists():
            messages.error(request, f"No se puede eliminar a {self.object.username} porque tiene préstamos activos pendientes de devolución.")
            return redirect('usuario_detail', pk=self.object.pk)
        return super().post(request, *args, **kwargs)
