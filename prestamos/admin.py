from django.contrib import admin
from .models import Prestamo, Devolucion, Multa, Reserva


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ('id', 'ejemplar', 'usuario', 'fecha_prestamo', 'fecha_limite', 'estado', 'esta_retrasado')
    list_filter = ('estado', 'fecha_prestamo', 'fecha_limite')
    search_fields = ('ejemplar__codigo', 'ejemplar__libro__titulo', 'usuario__username', 'usuario__first_name', 'usuario__last_name')
    readonly_fields = ('esta_retrasado',)
    date_hierarchy = 'fecha_prestamo'


@admin.register(Devolucion)
class DevolucionAdmin(admin.ModelAdmin):
    list_display = ('id', 'prestamo', 'fecha_devolucion', 'dias_retraso')
    list_filter = ('fecha_devolucion',)
    search_fields = ('prestamo__ejemplar__codigo', 'prestamo__usuario__username')


@admin.register(Multa)
class MultaAdmin(admin.ModelAdmin):
    list_display = ('id', 'devolucion', 'monto_diario', 'monto_total', 'pagada', 'fecha_pago')
    list_filter = ('pagada', 'fecha_pago')
    search_fields = ('devolucion__prestamo__usuario__username', 'devolucion__prestamo__ejemplar__codigo')


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('id', 'ejemplar', 'usuario', 'fecha_reserva', 'fecha_expiracion', 'estado')
    list_filter = ('estado', 'fecha_reserva')
    search_fields = ('ejemplar__codigo', 'usuario__username')
