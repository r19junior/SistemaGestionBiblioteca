from django import forms
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Prestamo, Devolucion, Multa, Reserva
from catalogo.models import Ejemplar


class PrestamoForm(forms.ModelForm):
    class Meta:
        model = Prestamo
        fields = ['usuario', 'ejemplar', 'fecha_prestamo', 'fecha_limite', 'observaciones']
        widgets = {
            'usuario': forms.Select(attrs={'class': 'form-select'}),
            'ejemplar': forms.Select(attrs={'class': 'form-select'}),
            'fecha_prestamo': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_limite': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Notas sobre el estado del libro al entregarse...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostrar usuarios que no estén bloqueados
        self.fields['usuario'].queryset = User.objects.filter(is_active=True).select_related('perfil').order_by('last_name', 'first_name')
        # Si es un nuevo préstamo, solo mostrar ejemplares disponibles
        if not self.instance.pk:
            self.fields['ejemplar'].queryset = Ejemplar.objects.filter(estado='disponible').select_related('libro').order_by('codigo')
        else:
            self.fields['ejemplar'].queryset = Ejemplar.objects.all().select_related('libro')


class DevolucionForm(forms.ModelForm):
    class Meta:
        model = Devolucion
        fields = ['fecha_devolucion', 'observaciones']
        widgets = {
            'fecha_devolucion': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Estado físico en que fue devuelto el ejemplar, comentarios...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.initial.get('fecha_devolucion'):
            self.initial['fecha_devolucion'] = timezone.now().date()


class MultaPagoForm(forms.ModelForm):
    class Meta:
        model = Multa
        fields = ['pagada', 'fecha_pago']
        widgets = {
            'pagada': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fecha_pago': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
