from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from catalogo.models import Ejemplar


def fecha_limite_default():
    return timezone.now().date() + timedelta(days=7)


class Prestamo(models.Model):
    ESTADOS = [
        ('activo', 'En Curso / Activo'),
        ('devuelto', 'Devuelto'),
        ('vencido', 'Vencido con Retraso'),
        ('perdido', 'Ejemplar Perdido'),
        ('cancelado', 'Cancelado'),
    ]

    ejemplar = models.ForeignKey(Ejemplar, on_delete=models.PROTECT, related_name='prestamos', verbose_name="Ejemplar Físico")
    usuario = models.ForeignKey(User, on_delete=models.PROTECT, related_name='prestamos', verbose_name="Lector / Usuario")
    fecha_prestamo = models.DateField(default=timezone.now, verbose_name="Fecha de Préstamo")
    fecha_limite = models.DateField(default=fecha_limite_default, verbose_name="Fecha Límite de Devolución")
    fecha_devolucion_real = models.DateField(null=True, blank=True, verbose_name="Fecha Real de Devolución")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='activo', verbose_name="Estado del Préstamo")
    observaciones = models.TextField(blank=True, verbose_name="Observaciones Iniciales")

    class Meta:
        verbose_name = "Préstamo"
        verbose_name_plural = "Préstamos en Circulación"
        ordering = ['-fecha_prestamo', '-id']

    def __str__(self):
        return f"Préstamo #{self.id}: {self.ejemplar.codigo} -> {self.usuario.get_full_name() or self.usuario.username}"

    @property
    def esta_retrasado(self):
        if self.estado == 'activo' and timezone.now().date() > self.fecha_limite:
            return True
        return False


class Devolucion(models.Model):
    prestamo = models.OneToOneField(Prestamo, on_delete=models.CASCADE, related_name='devolucion', verbose_name="Préstamo Asociado")
    fecha_devolucion = models.DateField(default=timezone.now, verbose_name="Fecha de Devolución")
    dias_retraso = models.PositiveIntegerField(default=0, verbose_name="Días de Retraso Calculados")
    observaciones = models.TextField(blank=True, verbose_name="Observaciones / Estado al Devolver")

    class Meta:
        verbose_name = "Devolución"
        verbose_name_plural = "Devoluciones Registradas"
        ordering = ['-fecha_devolucion', '-id']

    def __str__(self):
        return f"Devolución Préstamo #{self.prestamo.id} - Retraso: {self.dias_retraso} días"


class Multa(models.Model):
    devolucion = models.OneToOneField(Devolucion, on_delete=models.CASCADE, related_name='multa', verbose_name="Devolución Asociada")
    monto_diario = models.DecimalField(max_digits=6, decimal_places=2, default=1.00, verbose_name="Tarifa por Día de Retraso (S/)")
    monto_total = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Monto Total a Pagar (S/)")
    pagada = models.BooleanField(default=False, verbose_name="¿Multa Pagada?")
    fecha_pago = models.DateField(null=True, blank=True, verbose_name="Fecha en que se Realizó el Pago")

    class Meta:
        verbose_name = "Multa por Retraso"
        verbose_name_plural = "Multas y Sanciones"
        ordering = ['pagada', '-devolucion__fecha_devolucion']

    def __str__(self):
        estado_pago = "Pagada" if self.pagada else "PENDIENTE"
        return f"Multa S/ {self.monto_total} ({estado_pago}) - Lector: {self.devolucion.prestamo.usuario.get_full_name()}"


class Reserva(models.Model):
    ESTADOS = [
        ('activa', 'Reserva Activa'),
        ('cumplida', 'Convertida en Préstamo'),
        ('expirada', 'Expirada / No Reclamada'),
        ('cancelada', 'Cancelada'),
    ]

    ejemplar = models.ForeignKey(Ejemplar, on_delete=models.CASCADE, related_name='reservas', verbose_name="Ejemplar Reservado")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservas', verbose_name="Lector / Usuario")
    fecha_reserva = models.DateField(default=timezone.now, verbose_name="Fecha en que se Solicitó")
    fecha_expiracion = models.DateField(default=fecha_limite_default, verbose_name="Fecha Límite para Reclamar")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='activa', verbose_name="Estado de la Reserva")

    class Meta:
        verbose_name = "Reserva de Ejemplar"
        verbose_name_plural = "Reservas de Ejemplares"
        ordering = ['-fecha_reserva']

    def __str__(self):
        return f"Reserva de {self.ejemplar.codigo} para {self.usuario.username} ({self.estado})"
