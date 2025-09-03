# inventario/admin.py

from django.contrib import admin
from .models import Producto, Entrada, Salida, SolicitudRQ, ActividadLimpieza, AsignacionTurno, Empleado, Horario, LogHorario, Incidencia

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    """
    Personalización del panel de administrador para el modelo Producto.
    """
    list_display = ('id', 'nombre', 'stock', 'descripcion')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('nombre',)
    ordering = ('id',)

@admin.register(Entrada)
class EntradaAdmin(admin.ModelAdmin):
    """
    Personalización para el modelo Entrada.
    """
    list_display = ('id', 'producto', 'cantidad', 'fecha')
    list_filter = ('producto', 'fecha')
    search_fields = ('producto__nombre',)
    readonly_fields = ('fecha',) 
    autocomplete_fields = ('producto',)

@admin.register(Salida)
class SalidaAdmin(admin.ModelAdmin):
    """
    Personalización para el modelo Salida.
    """
    list_display = ('id', 'producto', 'cantidad', 'sector', 'fecha')
    list_filter = ('producto', 'fecha', 'sector')
    search_fields = ('producto__nombre',)
    readonly_fields = ('fecha',)
    autocomplete_fields = ('producto',)

@admin.register(SolicitudRQ)
class SolicitudRQAdmin(admin.ModelAdmin):
    """
    Personalización para el modelo SolicitudRQ.
    """
    list_display = ('id', 'numero_rq', 'producto', 'cantidad', 'fecha')
    search_fields = ('numero_rq', 'producto__nombre')
    list_filter = ('producto', 'fecha')
    readonly_fields = ('fecha', 'descripcion')
    autocomplete_fields = ('producto',)
    ordering = ('-fecha',)

@admin.register(ActividadLimpieza)
class ActividadLimpiezaAdmin(admin.ModelAdmin):
    """
    Admin para gestionar la lista de tareas de limpieza.
    """
    list_display = ('nombre',)
    search_fields = ('nombre',)

@admin.register(AsignacionTurno)
class AsignacionTurnoAdmin(admin.ModelAdmin):
    """
    Admin para ver y gestionar las asignaciones de turnos.
    """
    list_display = ('actividad', 'fecha', 'turno')
    list_filter = ('fecha', 'actividad', 'turno')
    search_fields = ('actividad__nombre',)
    autocomplete_fields = ('actividad',)
    # Añade una jerarquía de fechas para navegar fácilmente por año y mes
    date_hierarchy = 'fecha'


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre_apellido', 'puesto', 'sector')
    search_fields = ('nombre_apellido', 'puesto')
    list_filter = ('sector', 'puesto')

@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = ('empleado', 'fecha', 'texto_horario')
    list_filter = ('fecha', 'empleado')
    search_fields = ('empleado__nombre_apellido', 'texto_horario')
    date_hierarchy = 'fecha'



@admin.register(LogHorario)
class LogHorarioAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'usuario', 'accion', 'detalle')
    list_filter = ('usuario', 'accion', 'timestamp')
    search_fields = ('usuario__username', 'detalle')
    readonly_fields = ('timestamp', 'usuario', 'accion', 'detalle')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
    
@admin.register(Incidencia)
class IncidenciaAdmin(admin.ModelAdmin):
    list_display = ('novedad', 'fecha_incidencia', 'operador', 'turno', 'fecha_creacion')
    list_filter = ('fecha_incidencia', 'turno', 'operador')
    search_fields = ('novedad', 'detalle', 'operador__nombre_apellido')
