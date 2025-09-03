# inventario/forms.py
from django import forms
from .models import Producto, Entrada, Salida, SolicitudRQ, Incidencia

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Laptop'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ej: Laptop de 15 pulgadas, 16GB RAM'}),
        }

# --- Formularios de Entradas ---
class RegistrarEntradaForm(forms.ModelForm):
    class Meta:
        model = Entrada
        fields = ['producto', 'cantidad']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }

class EditarEntradaForm(forms.ModelForm):
    class Meta:
        model = Entrada
        fields = ['cantidad']
        widgets = {
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }

# --- Formularios de Salidas ---
class RegistrarSalidaForm(forms.ModelForm):
    class Meta:
        model = Salida
        fields = ['producto', 'cantidad', 'sector']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'sector': forms.Select(attrs={'class': 'form-select'}),
        }

class EditarSalidaForm(forms.ModelForm):
    class Meta:
        model = Salida
        fields = ['cantidad', 'sector'] 
        widgets = {
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'sector': forms.Select(attrs={'class': 'form-select'}),
        }


# --- Formulario de Solicitud RQ ---
class SolicitudRQForm(forms.ModelForm):
    class Meta:
        model = SolicitudRQ
        fields = ['producto', 'cantidad', 'numero_rq']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'numero_rq': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: N° 12'}),
        }


class IncidenciaForm(forms.ModelForm):
    class Meta:
        model = Incidencia
        fields = ['correo', 'fecha_incidencia', 'operador', 'turno', 'novedad', 'detalle']
        widgets = {
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.com'}),
            'fecha_incidencia': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'operador': forms.Select(attrs={'class': 'form-select'}),
            'turno': forms.Select(attrs={'class': 'form-select'}),
            'novedad': forms.TextInput(attrs={'class': 'form-control'}),
            'detalle': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

