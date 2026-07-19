from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views import View
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from .models import Prestamo, Devolucion, Multa, Reserva
from .forms import PrestamoForm, DevolucionForm, MultaPagoForm
from catalogo.models import Ejemplar
from usuarios.mixins import PersonalAutorizadoMixin


class PrestamoListView(ListView):
    model = Prestamo
    template_name = 'prestamos/prestamo_list.html'
    context_object_name = 'prestamos'
    paginate_by = 12

    def get_queryset(self):
        queryset = Prestamo.objects.select_related('ejemplar__libro', 'usuario__perfil').order_by('-fecha_prestamo', '-id')
        q = self.request.GET.get('q')
        estado = self.request.GET.get('estado')
        if q:
            queryset = queryset.filter(
                Q(ejemplar__codigo__icontains=q) |
                Q(ejemplar__libro__titulo__icontains=q) |
                Q(usuario__username__icontains=q) |
                Q(usuario__first_name__icontains=q) |
                Q(usuario__last_name__icontains=q)
            ).distinct()
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['estados'] = Prestamo.ESTADOS
        return context


class PrestamoDetailView(DetailView):
    model = Prestamo
    template_name = 'prestamos/prestamo_detail.html'
    context_object_name = 'prestamo'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if hasattr(self.object, 'devolucion'):
            context['devolucion'] = self.object.devolucion
            if hasattr(self.object.devolucion, 'multa'):
                context['multa'] = self.object.devolucion.multa
        if self.object.estado == 'activo':
            context['devolucion_form'] = DevolucionForm()
        return context


class PrestamoCreateView(PersonalAutorizadoMixin, SuccessMessageMixin, CreateView):
    model = Prestamo
    form_class = PrestamoForm
    template_name = 'prestamos/prestamo_form.html'
    success_url = reverse_lazy('prestamo_list')
    success_message = "¡Préstamo registrado y ejemplar actualizado a 'Prestado' exitosamente!"

    def get_initial(self):
        initial = super().get_initial()
        ejemplar_id = self.request.GET.get('ejemplar')
        usuario_id = self.request.GET.get('usuario')
        if ejemplar_id:
            initial['ejemplar'] = ejemplar_id
        if usuario_id:
            initial['usuario'] = usuario_id
        return initial

    def form_valid(self, form):
        with transaction.atomic():
            ejemplar = form.cleaned_data['ejemplar']
            usuario = form.cleaned_data['usuario']

            # Validar que el ejemplar siga disponible
            if ejemplar.estado != 'disponible':
                form.add_error('ejemplar', f"El ejemplar {ejemplar.codigo} se encuentra en estado '{ejemplar.get_estado_display()}' y no puede ser prestado.")
                return self.form_invalid(form)

            # Validar si el usuario está bloqueado en su perfil
            if hasattr(usuario, 'perfil') and usuario.perfil.bloqueado:
                form.add_error('usuario', f"El lector {usuario.get_full_name()} está BLOQUEADO en el sistema por sanciones o multas pendientes.")
                return self.form_invalid(form)

            # Guardar el préstamo
            prestamo = form.save()

            # Cambiar el estado del ejemplar a 'prestado'
            ejemplar.estado = 'prestado'
            ejemplar.save()

        return super().form_valid(form)


class DevolucionCreateView(PersonalAutorizadoMixin, View):
    def post(self, request, prestamo_id):
        prestamo = get_object_or_404(Prestamo, pk=prestamo_id)
        if prestamo.estado != 'activo':
            messages.error(request, "Este préstamo ya ha sido procesado anteriormente y no está activo.")
            return redirect('prestamo_detail', pk=prestamo.pk)

        form = DevolucionForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                fecha_dev = form.cleaned_data['fecha_devolucion']
                observaciones = form.cleaned_data['observaciones']

                # Calcular retraso en días
                dias_retraso = 0
                if fecha_dev > prestamo.fecha_limite:
                    dias_retraso = (fecha_dev - prestamo.fecha_limite).days

                # Crear el registro de Devolución
                devolucion = Devolucion.objects.create(
                    prestamo=prestamo,
                    fecha_devolucion=fecha_dev,
                    dias_retraso=dias_retraso,
                    observaciones=observaciones
                )

                # Si hay retraso, generar la Multa automáticamente
                if dias_retraso > 0:
                    Multa.objects.create(
                        devolucion=devolucion,
                        monto_diario=1.00,
                        monto_total=dias_retraso * 1.00,
                        pagada=False
                    )
                    messages.warning(request, f"¡Atención! Se generó una multa por {dias_retraso} día(s) de retraso con un total de S/ {dias_retraso * 1.00:.2f}.")
                else:
                    messages.success(request, "¡Devolución registrada a tiempo sin retrasos ni multas!")

                # Actualizar el préstamo
                prestamo.estado = 'devuelto'
                prestamo.fecha_devolucion_real = fecha_dev
                prestamo.save()

                # Devolver el ejemplar a 'disponible'
                ejemplar = prestamo.ejemplar
                ejemplar.estado = 'disponible'
                ejemplar.save()

            return redirect('prestamo_detail', pk=prestamo.pk)
        else:
            messages.error(request, "Por favor verifica la fecha y datos ingresados en la devolución.")
            return redirect('prestamo_detail', pk=prestamo.pk)


class MultaListView(ListView):
    model = Multa
    template_name = 'prestamos/multa_list.html'
    context_object_name = 'multas'
    paginate_by = 12

    def get_queryset(self):
        queryset = Multa.objects.select_related('devolucion__prestamo__usuario', 'devolucion__prestamo__ejemplar__libro').order_by('pagada', '-devolucion__fecha_devolucion')
        q = self.request.GET.get('q')
        estado = self.request.GET.get('estado')
        if q:
            queryset = queryset.filter(
                Q(devolucion__prestamo__usuario__username__icontains=q) |
                Q(devolucion__prestamo__usuario__first_name__icontains=q) |
                Q(devolucion__prestamo__usuario__last_name__icontains=q) |
                Q(devolucion__prestamo__ejemplar__codigo__icontains=q)
            ).distinct()
        if estado == 'pagadas':
            queryset = queryset.filter(pagada=True)
        elif estado == 'pendientes':
            queryset = queryset.filter(pagada=False)
        return queryset


class PagarMultaView(PersonalAutorizadoMixin, View):
    def post(self, request, multa_id):
        multa = get_object_or_404(Multa, pk=multa_id)
        if not multa.pagada:
            multa.pagada = True
            multa.fecha_pago = timezone.now().date()
            multa.save()
            messages.success(request, f"¡La multa de S/ {multa.monto_total:.2f} ha sido marcada como PAGADA con éxito!")
        else:
            messages.info(request, "Esta multa ya había sido pagada con anterioridad.")
        return redirect('multa_list')
