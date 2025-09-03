from django.db import models
from django.conf import settings

class Producto(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre del Producto')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción')
    stock = models.PositiveIntegerField(default=0, verbose_name='Stock Actual')

    def __str__(self):
        return self.nombre

class Entrada(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, verbose_name='Producto')
    cantidad = models.PositiveIntegerField(verbose_name='Cantidad')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Entrada')

    def __str__(self):
        return f"Entrada de {self.cantidad} a {self.producto.nombre} el {self.fecha.strftime('%d/%m/%Y')}"

    def save(self, *args, **kwargs):
        self.producto.stock += self.cantidad
        self.producto.save()
        super(Entrada, self).save(*args, **kwargs)

class Salida(models.Model):
    SECTOR_CHOICES = [
        ('ADMINISTRACION', 'Administración'),
        ('MKT', 'Marketing'),
        ('ATC', 'Atención al Cliente'),
        ('CAJA', 'Cajas'),
        ('GASTRONOMIA', 'Gastronomía'),
        ('LIMPIEZA', 'Limpieza'),
        ('MANTENIMIENTO', 'Mantenimiento'),
        ('MONITOREO', 'Monitoreo'),
        ('RRHH', 'RRHH'),
        ('SALA', 'Sala'),
        ('SEGURIDAD', 'Seguridad'),
        ('SISTEMAS', 'Sistemas'),
        ('SLOT', 'Slot'),
        ('TESORERIA', 'Tesorería'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, verbose_name='Producto')
    cantidad = models.PositiveIntegerField(verbose_name='Cantidad')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Salida')
    sector = models.CharField(max_length=50, choices=SECTOR_CHOICES, verbose_name='Sector de Destino', default='SISTEMAS')
    color_sector = models.CharField(max_length=7, default='#343a40', verbose_name='Color del Sector', editable=False)

    def __str__(self):
        return f"Salida de {self.cantidad} de {self.producto.nombre} a {self.get_sector_display()}"

    def save(self, *args, **kwargs):
        # vvv PALETA DE COLORES OSCUROS ACTUALIZADA vvv
        color_map = {
            'SEGURIDAD': '#343a40',      # Gris Oscuro (casi negro)
            'SLOT': '#800000',           # Bordo
            'TESORERIA': '#721c24',      # Rojo Oscuro
            'SALA': '#b36b00',           # Naranja Oscuro
            'ADMINISTRACION': '#856404', # Amarillo Oscuro (dorado)
            'SISTEMAS': '#155724',       # Verde Oscuro
            'GASTRONOMIA': '#0c5460',    # Cian Oscuro (teal)
            'MONITOREO': '#6c757d',      # Gris Muted
            'MANTENIMIENTO': '#004085',   # Azul Oscuro
            'LIMPIEZA': '#547a8b',       # Celeste Apagado
            'CAJA': '#491249',           # Morado Oscuro
            'ATC': '#5a6268',            # Gris Medio
            'RRHH': '#721c47',           # Rosa Oscuro
            'MKT': '#38006b',            # Púrpura Oscuro
        }
        self.color_sector = color_map.get(self.sector, '#343a40')

        if self._state.adding:
            if self.producto.stock < self.cantidad:
                raise ValueError("No hay stock suficiente para realizar la salida.")
            self.producto.stock -= self.cantidad
            self.producto.save()

        super(Salida, self).save(*args, **kwargs)
        
class SolicitudRQ(models.Model):
    # El ID (número) se crea automáticamente
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, verbose_name='Producto Solicitado')
    cantidad = models.PositiveIntegerField(verbose_name='Cantidad Solicitada')
    numero_rq = models.CharField(max_length=50, unique=True, verbose_name='Número de RQ')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Solicitud')
    descripcion = models.TextField(blank=True, verbose_name='Descripción Automática', editable=False)

    def __str__(self):
        return f"RQ {self.numero_rq} - {self.cantidad} de {self.producto.nombre}"

    def save(self, *args, **kwargs):
        # Generamos la descripción automáticamente antes de guardar
        self.descripcion = f"Solicitud con número de RQ {self.numero_rq} para {self.cantidad} unidad(es) del producto '{self.producto.nombre}'."
        super(SolicitudRQ, self).save(*args, **kwargs)

# models para cronograma limpieza
class ActividadLimpieza(models.Model):
    nombre = models.CharField(max_length=200, unique=True, verbose_name='Nombre de la Actividad')
    def __str__(self):
        return self.nombre
    class Meta:
        ordering = ['nombre']
        verbose_name = "Actividad de Limpieza"
        verbose_name_plural = "Actividades de Limpieza"

class AsignacionTurno(models.Model):
    TURNO_CHOICES = [('M', 'Mañana'), ('T', 'Tarde'), ('N', 'Noche')]
    actividad = models.ForeignKey(ActividadLimpieza, on_delete=models.CASCADE, related_name='asignaciones')
    fecha = models.DateField(verbose_name='Fecha de Asignación')
    turno = models.CharField(max_length=1, choices=TURNO_CHOICES, verbose_name='Turno Asignado')
    def __str__(self):
        return f"{self.actividad.nombre} - {self.fecha} ({self.get_turno_display()})"
    class Meta:
        unique_together = ('actividad', 'fecha', 'turno')
        ordering = ['fecha', 'actividad']

# models para los horarios
class Empleado(models.Model):
    """ Almacena la información de cada empleado. """
    nombre_apellido = models.CharField(max_length=100, unique=True, verbose_name='Nombre y Apellido')
    puesto = models.CharField(max_length=100, verbose_name='Puesto')
    sector = models.CharField(max_length=100, default='Limpieza', verbose_name='Sector')

    def __str__(self):
        return self.nombre_apellido

    class Meta:
        ordering = ['nombre_apellido']
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"

class Horario(models.Model):
    """ Almacena el horario de un empleado para una fecha específica. """
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='horarios')
    fecha = models.DateField(verbose_name='Fecha')
    texto_horario = models.CharField(max_length=50, verbose_name='Horario o Estado', help_text="Ej: '06:00 a 14:00' o 'FRANCO'")
    color = models.CharField(max_length=7, default='#1e1e1e', verbose_name='Color de Fondo')
    nota = models.TextField(blank=True, null=True, verbose_name='Nota Adicional')

    def __str__(self):
        return f"{self.empleado.nombre_apellido} - {self.fecha}: {self.texto_horario}"

    class Meta:
        # Evita que un empleado tenga dos horarios para el mismo día
        unique_together = ('empleado', 'fecha')
        ordering = ['fecha', 'empleado']


class LogHorario(models.Model):
    """ Registra los cambios hechos en el modelo Horario por usuarios específicos. """
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name='Usuario')
    accion = models.CharField(max_length=50, verbose_name='Acción')
    detalle = models.TextField(verbose_name='Detalle del Cambio')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Fecha y Hora')

    def __str__(self):
        return f"[{self.timestamp.strftime('%d/%m/%Y %H:%M')}] {self.usuario}: {self.accion}"

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Registro de Horario"
        verbose_name_plural = "Registros de Horarios"



class Incidencia(models.Model):
    TURNO_CHOICES = [
        ('MAÑANA', 'Mañana'),
        ('TARDE', 'Tarde'),
        ('NOCHE', 'Noche'),
    ]

    correo = models.EmailField(verbose_name='Correo de Contacto')
    fecha_incidencia = models.DateField(verbose_name='Fecha de la Incidencia')
    operador = models.ForeignKey(Empleado, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Operador Involucrado')
    turno = models.CharField(max_length=10, choices=TURNO_CHOICES, verbose_name='Turno')
    novedad = models.CharField(max_length=255, verbose_name='Novedad / Título')
    detalle = models.TextField(verbose_name='Detalle de la Incidencia')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Registro')

    def __str__(self):
        return f"{self.novedad} - {self.fecha_incidencia}"

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = "Incidencia"
        verbose_name_plural = "Incidencias"

