from django.contrib.auth.mixins import AccessMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied


class PersonalAutorizadoMixin(AccessMixin):
    """
    Verifica que el usuario esté autenticado y sea personal de la biblioteca
    (rol 'bibliotecario', 'admin' o superusuario de Django).
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        es_autorizado = request.user.is_superuser
        if not es_autorizado and hasattr(request.user, 'perfil'):
            if request.user.perfil.rol in ['bibliotecario', 'admin']:
                es_autorizado = True

        if not es_autorizado:
            messages.error(request, "Acceso restringido: Esta acción o sección es exclusiva para el personal bibliotecario o administradores.")
            return redirect('inicio')

        return super().dispatch(request, *args, **kwargs)


class AdminRequiredMixin(AccessMixin):
    """
    Verifica que el usuario sea exclusivamente un Administrador (o superusuario).
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        es_admin = request.user.is_superuser
        if not es_admin and hasattr(request.user, 'perfil'):
            if request.user.perfil.rol == 'admin':
                es_admin = True

        if not es_admin:
            messages.error(request, "Acceso restringido: Se requieren permisos de Administrador General para esta función.")
            return redirect('inicio')

        return super().dispatch(request, *args, **kwargs)
