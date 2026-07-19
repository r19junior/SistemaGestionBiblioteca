from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):
    ROLES = [
        ('lector', 'Lector / Estudiante'),
        ('bibliotecario', 'Personal Bibliotecario'),
        ('admin', 'Administrador General'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    dni = models.CharField(max_length=20, unique=True, verbose_name="DNI / Documento de Identidad")
    telefono = models.CharField(max_length=20, blank=True, verbose_name="Teléfono / Celular")
    direccion = models.CharField(max_length=200, blank=True, verbose_name="Dirección de Domicilio")
    rol = models.CharField(max_length=20, choices=ROLES, default='lector', verbose_name="Rol en el Sistema")
    bloqueado = models.BooleanField(
        default=False, 
        verbose_name="¿Usuario Bloqueado?", 
        help_text="Impide realizar nuevos préstamos si tiene sanciones o multas impagas."
    )

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuarios"
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        nombre_completo = self.user.get_full_name() or self.user.username
        return f"{nombre_completo} ({self.get_rol_display()}) - DNI: {self.dni}"

    @property
    def prestamos_activos_count(self):
        return self.user.prestamos.filter(estado='activo').count()
