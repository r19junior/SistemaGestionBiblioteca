from django import forms
from django.contrib.auth.models import User
from .models import Perfil


class UsuarioCreateForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Nombre de Usuario (Único)",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. jperez'})
    )
    first_name = forms.CharField(
        max_length=150,
        label="Nombres",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Juan'})
    )
    last_name = forms.CharField(
        max_length=150,
        label="Apellidos",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Pérez Gómez'})
    )
    email = forms.EmailField(
        required=False,
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Ej. juan.perez@email.com'})
    )
    dni = forms.CharField(
        max_length=20,
        label="DNI / Documento de Identidad",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. 72345678'})
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        label="Teléfono / Celular",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. 987654321'})
    )
    direccion = forms.CharField(
        max_length=200,
        required=False,
        label="Dirección de Domicilio",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Av. Lima 123'})
    )
    rol = forms.ChoiceField(
        choices=Perfil.ROLES,
        initial='lector',
        label="Rol en el Sistema",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nombre de usuario ya está registrado en el sistema.")
        return username

    def clean_dni(self):
        dni = self.cleaned_data['dni']
        if Perfil.objects.filter(dni=dni).exists():
            raise forms.ValidationError("Este DNI ya está registrado para otro usuario.")
        return dni

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['dni']  # Por defecto contraseña es su DNI
        )
        perfil = Perfil.objects.create(
            user=user,
            dni=self.cleaned_data['dni'],
            telefono=self.cleaned_data['telefono'],
            direccion=self.cleaned_data['direccion'],
            rol=self.cleaned_data['rol']
        )
        return user


class UsuarioUpdateForm(forms.Form):
    first_name = forms.CharField(
        max_length=150,
        label="Nombres",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        label="Apellidos",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=False,
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    dni = forms.CharField(
        max_length=20,
        label="DNI / Documento de Identidad",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        label="Teléfono / Celular",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    direccion = forms.CharField(
        max_length=200,
        required=False,
        label="Dirección de Domicilio",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    rol = forms.ChoiceField(
        choices=Perfil.ROLES,
        label="Rol en el Sistema",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    bloqueado = forms.BooleanField(
        required=False,
        label="¿Usuario Bloqueado?",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    def __init__(self, *args, **kwargs):
        self.user_instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)
        if self.user_instance:
            self.fields['first_name'].initial = self.user_instance.first_name
            self.fields['last_name'].initial = self.user_instance.last_name
            self.fields['email'].initial = self.user_instance.email
            if hasattr(self.user_instance, 'perfil'):
                self.fields['dni'].initial = self.user_instance.perfil.dni
                self.fields['telefono'].initial = self.user_instance.perfil.telefono
                self.fields['direccion'].initial = self.user_instance.perfil.direccion
                self.fields['rol'].initial = self.user_instance.perfil.rol
                self.fields['bloqueado'].initial = self.user_instance.perfil.bloqueado

    def clean_dni(self):
        dni = self.cleaned_data['dni']
        perfil_query = Perfil.objects.filter(dni=dni)
        if self.user_instance and hasattr(self.user_instance, 'perfil'):
            perfil_query = perfil_query.exclude(pk=self.user_instance.perfil.pk)
        if perfil_query.exists():
            raise forms.ValidationError("Este DNI ya pertenece a otro usuario registrado.")
        return dni

    def save(self):
        if not self.user_instance:
            return None
        self.user_instance.first_name = self.cleaned_data['first_name']
        self.user_instance.last_name = self.cleaned_data['last_name']
        self.user_instance.email = self.cleaned_data['email']
        self.user_instance.save()

        if hasattr(self.user_instance, 'perfil'):
            perfil = self.user_instance.perfil
            perfil.dni = self.cleaned_data['dni']
            perfil.telefono = self.cleaned_data['telefono']
            perfil.direccion = self.cleaned_data['direccion']
            perfil.rol = self.cleaned_data['rol']
            perfil.bloqueado = self.cleaned_data['bloqueado']
            perfil.save()
        else:
            Perfil.objects.create(
                user=self.user_instance,
                dni=self.cleaned_data['dni'],
                telefono=self.cleaned_data['telefono'],
                direccion=self.cleaned_data['direccion'],
                rol=self.cleaned_data['rol'],
                bloqueado=self.cleaned_data['bloqueado']
            )
        return self.user_instance
