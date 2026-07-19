from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Perfil


class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name_plural = 'Perfil de Lector/Bibliotecario'


# Desregistrar y volver a registrar User con PerfilInline
admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (PerfilInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_rol', 'get_dni', 'is_staff')
    list_filter = BaseUserAdmin.list_filter + ('perfil__rol', 'perfil__bloqueado')

    def get_rol(self, instance):
        return instance.perfil.get_rol_display() if hasattr(instance, 'perfil') else '-'
    get_rol.short_description = 'Rol'

    def get_dni(self, instance):
        return instance.perfil.dni if hasattr(instance, 'perfil') else '-'
    get_dni.short_description = 'DNI'


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('dni', 'user', 'rol', 'telefono', 'bloqueado')
    list_filter = ('rol', 'bloqueado')
    search_fields = ('dni', 'user__username', 'user__first_name', 'user__last_name')
