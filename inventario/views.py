from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from .models import Producto, Entrada, Salida, SolicitudRQ, ActividadLimpieza, AsignacionTurno, Empleado, Horario, LogHorario, Incidencia
from .forms import ProductoForm, RegistrarEntradaForm, EditarEntradaForm, RegistrarSalidaForm, EditarSalidaForm, SolicitudRQForm, IncidenciaForm
from datetime import date, timedelta
from django.utils.dateparse import parse_date
import calendar
import re
import json
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.cache import cache_control
from django.contrib.auth import logout
from django.core.paginator import Paginator

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def login_redirect_view(request):
    # Primero, revisamos si es un superusuario. Ellos siempre tienen la máxima prioridad.
    if request.user.is_superuser:
        return redirect('inventario_automatico')

    # Si no es superusuario, ahora sí revisamos si pertenece al grupo "Referentes"
    elif request.user.groups.filter(name='Referentes').exists():
        return redirect('vista_cronograma')

    # Para cualquier otro tipo de usuario (ej: Admin Solo Lectura)
    else:
        return redirect('inventario_automatico')
    
def custom_logout_view(request):
    logout(request)
    return redirect('login')


@login_required
@permission_required('inventario.view_producto', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def inventario_automatico(request):
    productos = Producto.objects.all()
    return render(request, 'inventario/inventario_automatico.html', {'productos': productos})

@login_required
@permission_required('inventario.add_producto', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inventario_automatico')
    else:
        form = ProductoForm()
    return render(request, 'inventario/crear_producto.html', {'form': form})

# 2. Actualiza la vista para REGISTRAR ENTRADA
@login_required
@permission_required('inventario.add_entrada', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def registrar_entrada(request):
    if request.method == 'POST':
        form = RegistrarEntradaForm(request.POST) # <-- CAMBIO AQUÍ
        if form.is_valid():
            form.save()
            return redirect('inventario_automatico')
    else:
        form = RegistrarEntradaForm() # <-- CAMBIO AQUÍ
    return render(request, 'inventario/registrar_entrada.html', {'form': form})

# 3. Actualiza la vista para REGISTRAR SALIDA
@login_required
@permission_required('inventario.add_salida', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def registrar_salida(request):
    if request.method == 'POST':
        form = RegistrarSalidaForm(request.POST) # <-- CAMBIO AQUÍ
        if form.is_valid():
            try:
                form.save()
                return redirect('inventario_automatico')
            except ValueError as e:
                form.add_error(None, str(e))
    else:
        form = RegistrarSalidaForm() # <-- CAMBIO AQUÍ
    return render(request, 'inventario/registrar_salida.html', {'form': form})

@login_required
@permission_required('inventario.view_entrada', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def registro_movimientos(request):
    entradas = Entrada.objects.all().order_by('-fecha')
    salidas = Salida.objects.all().order_by('-fecha')
    return render(request, 'inventario/registro_movimientos.html', {
        'entradas': entradas,
        'salidas': salidas
    })

@login_required
@permission_required('inventario.delete_producto', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_producto(request, producto_id):
    # Usamos get_object_or_404 para obtener el producto. Si no existe, mostrará un error 404.
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.delete()
        # Redirigimos al usuario de vuelta a la lista de inventario.
        return redirect('inventario_automatico')
    # Si alguien intenta acceder a la URL con GET, simplemente lo redirigimos.
    return redirect('inventario_automatico')

@login_required
@permission_required('inventario.change_producto', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editar_producto(request, producto_id):
    # Obtenemos el producto que se quiere editar
    producto = get_object_or_404(Producto, id=producto_id)
    
    if request.method == 'POST':
        # Si el método es POST, significa que el usuario está guardando cambios.
        # Pasamos request.POST para procesar los datos enviados y 'instance=producto'
        # para indicarle a Django que estamos actualizando ese producto en particular.
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('inventario_automatico')
    else:
        # Si el método es GET, significa que el usuario acaba de entrar a la página.
        # Creamos el formulario y le pasamos 'instance=producto' para que los campos
        # se rellenen con los datos actuales del producto.
        form = ProductoForm(instance=producto)
        
    # Renderizamos la plantilla del formulario de edición
    return render(request, 'inventario/editar_producto.html', {'form': form})

@login_required
@permission_required('inventario.delete_entrada', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_entrada(request, entrada_id):
    entrada = get_object_or_404(Entrada, id=entrada_id)
    producto = entrada.producto

    if request.method == 'POST':
        # Revertir el stock: restar la cantidad de la entrada que se va a eliminar
        if producto.stock >= entrada.cantidad:
            producto.stock -= entrada.cantidad
            producto.save()
            entrada.delete()
        else:
            # Manejar caso de error (no debería pasar si la lógica es correcta)
            # Puedes agregar un mensaje de error aquí si quieres.
            pass
        return redirect('registro_movimientos')
    return redirect('registro_movimientos')


@login_required
@permission_required('inventario.delete_salida', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_salida(request, salida_id):
    salida = get_object_or_404(Salida, id=salida_id)
    producto = salida.producto

    if request.method == 'POST':
        # Revertir el stock: sumar la cantidad de la salida que se va a eliminar
        producto.stock += salida.cantidad
        producto.save()
        salida.delete()
        return redirect('registro_movimientos')
    return redirect('registro_movimientos')


@login_required
@permission_required('inventario.change_entrada', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editar_entrada(request, entrada_id):
    entrada = get_object_or_404(Entrada, id=entrada_id)
    producto = entrada.producto
    cantidad_original = entrada.cantidad

    if request.method == 'POST':
        form = EditarEntradaForm(request.POST, instance=entrada) # <-- CAMBIO AQUÍ
        if form.is_valid():
            nueva_cantidad = form.cleaned_data['cantidad']
            diferencia = nueva_cantidad - cantidad_original
            if producto.stock + diferencia < 0:
                form.add_error('cantidad', 'No se puede reducir la cantidad a este valor, el stock resultante sería negativo.')
            else:
                producto.stock += diferencia
                producto.save()
                form.save()
                return redirect('registro_movimientos')
    else:
        form = EditarEntradaForm(instance=entrada) # <-- CAMBIO AQUÍ
        
    return render(request, 'inventario/editar_entrada.html', {'form': form, 'entrada': entrada})

# 5. Actualiza la vista para EDITAR SALIDA
@login_required
@permission_required('inventario.change_salida', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editar_salida(request, salida_id):
    salida = get_object_or_404(Salida, id=salida_id)
    producto = salida.producto
    cantidad_original = salida.cantidad

    if request.method == 'POST':
        form = EditarSalidaForm(request.POST, instance=salida) # <-- CAMBIO AQUÍ
        if form.is_valid():
            nueva_cantidad = form.cleaned_data['cantidad']
            diferencia = cantidad_original - nueva_cantidad
            if producto.stock + diferencia < 0:
                form.add_error('cantidad', 'No se puede aumentar la cantidad a este valor, no hay stock suficiente.')
            else:
                producto.stock += diferencia
                producto.save()
                form.save()
                return redirect('registro_movimientos')
    else:
        form = EditarSalidaForm(instance=salida) # <-- CAMBIO AQUÍ
        
    return render(request, 'inventario/editar_salida.html', {'form': form, 'salida': salida})

@login_required
@permission_required('inventario.add_solicitudrq', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def crear_solicitud_rq(request):
    if request.method == 'POST':
        form = SolicitudRQForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('registro_solicitudes_rq')
    else:
        form = SolicitudRQForm()
    return render(request, 'inventario/crear_solicitud_rq.html', {'form': form})


@login_required
@permission_required('inventario.view_solicitudrq', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def registro_solicitudes_rq(request):
    solicitudes = SolicitudRQ.objects.all().order_by('-fecha')
    return render(request, 'inventario/registro_solicitudes_rq.html', {'solicitudes': solicitudes})


@login_required
@permission_required('inventario.change_solicitudrq', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editar_solicitud_rq(request, solicitud_id):
    solicitud = get_object_or_404(SolicitudRQ, id=solicitud_id)
    if request.method == 'POST':
        form = SolicitudRQForm(request.POST, instance=solicitud)
        if form.is_valid():
            form.save()
            return redirect('registro_solicitudes_rq')
    else:
        form = SolicitudRQForm(instance=solicitud)
    return render(request, 'inventario/editar_solicitud_rq.html', {'form': form, 'solicitud': solicitud})


@login_required
@permission_required('inventario.delete_solicitudrq', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_solicitud_rq(request, solicitud_id):
    solicitud = get_object_or_404(SolicitudRQ, id=solicitud_id)
    if request.method == 'POST':
        solicitud.delete()
        return redirect('registro_solicitudes_rq')
    # Redirigir si se accede por GET para evitar borrado accidental
    return redirect('registro_solicitudes_rq')

# views de cronograma de limpieza
# vvv REEMPLAZA ESTA VISTA COMPLETA vvv
@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def vista_cronograma_mensual(request, year=None, month=None):
    if year is None or month is None:
        today = date.today()
        return redirect('vista_cronograma_mensual', year=today.year, month=today.month)

    # La lógica para preparar los datos no cambia
    cal = calendar.Calendar()
    month_days = cal.monthdatescalendar(year, month)
    actividades = ActividadLimpieza.objects.all()
    asignaciones = AsignacionTurno.objects.filter(fecha__year=year, fecha__month=month)
    asignaciones_por_dia = {}
    for a in asignaciones:
        if a.fecha not in asignaciones_por_dia:
            asignaciones_por_dia[a.fecha] = {}
        if a.actividad.id not in asignaciones_por_dia[a.fecha]:
            asignaciones_por_dia[a.fecha][a.actividad.id] = set()
        asignaciones_por_dia[a.fecha][a.actividad.id].add(a.turno)

    current_date = date(year, month, 1)
    prev_month_date = current_date - timedelta(days=1)
    next_month_date = current_date + timedelta(days=32)

    context = {
        'actividades': actividades,
        'month_days': month_days,
        'current_date': current_date,
        'prev_month_date': prev_month_date,
        'next_month_date': next_month_date,
        'asignaciones_por_dia': asignaciones_por_dia,
        'turno_choices': AsignacionTurno.TURNO_CHOICES,
    }

    # Ahora solo renderizamos UN archivo
    return render(request, 'inventario/cronograma_mensual.html', context)


@login_required
@permission_required('inventario.change_asignacionturno', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def gestionar_asignacion(request):
    if request.method == 'POST':
        actividad_id = request.POST.get('actividad_id')
        fecha_str = request.POST.get('fecha')
        turno = request.POST.get('turno')
        fecha = parse_date(fecha_str)
        actividad = get_object_or_404(ActividadLimpieza, id=actividad_id)
        
        # Busca si ya existe una asignación para borrarla (toggle)
        asignacion, created = AsignacionTurno.objects.get_or_create(
            actividad=actividad,
            fecha=fecha,
            turno=turno
        )
        
        # Si no fue creada, significa que ya existía, entonces la borramos
        if not created:
            asignacion.delete()
            
    return redirect('vista_cronograma_mensual', year=fecha.year, month=fecha.month)

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def gestionar_actividades(request):
    actividades = ActividadLimpieza.objects.all()
    if request.method == 'POST':
        nombre_actividad = request.POST.get('nombre')
        if nombre_actividad:
            ActividadLimpieza.objects.get_or_create(nombre=nombre_actividad)
        return redirect('gestionar_actividades')
    return render(request, 'inventario/gestionar_actividades.html', {'actividades': actividades})


@login_required
@permission_required('inventario.delete_actividadlimpieza', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_actividad(request, actividad_id):
    actividad = get_object_or_404(ActividadLimpieza, id=actividad_id)
    if request.method == 'POST':
        actividad.delete()
    return redirect('gestionar_actividades')

# views para horario
@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def vista_horarios_mensual(request, year=None, month=None):
    if year is None or month is None:
        today = date.today()
        return redirect('vista_horarios_mensual', year=today.year, month=today.month)

    cal = calendar.Calendar()
    month_days = cal.monthdatescalendar(year, month)

    empleados = Empleado.objects.all()
    horarios = Horario.objects.filter(
        fecha__year=year,
        fecha__month=month
    ).select_related('empleado')

    horarios_dict = {}
    for h in horarios:
        if h.empleado_id not in horarios_dict:
            horarios_dict[h.empleado_id] = {}
        horarios_dict[h.empleado_id][h.fecha] = {
            'texto_horario': h.texto_horario,
            'color': h.color,
            'nota': h.nota,
        }

    current_date = date(year, month, 1)
    prev_month_date = current_date - timedelta(days=1)
    next_month_date = current_date + timedelta(days=32)

    context = {
        'empleados': empleados,
        'month_days': month_days,
        'current_date': current_date,
        'prev_month_date': prev_month_date,
        'next_month_date': next_month_date,
        'horarios_dict': horarios_dict,
    }

    # Volvemos a la lógica de renderizar una sola plantilla que se adapta
    return render(request, 'inventario/horarios_mensual.html', context)


# inventario/views.py
@login_required
@permission_required('inventario.change_empleado', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def gestionar_empleados(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre_apellido')
        puesto = request.POST.get('puesto')
        empleado_id = request.POST.get('empleado_id')

        if empleado_id: # Editando
            empleado = get_object_or_404(Empleado, id=empleado_id)
            empleado.nombre_apellido = nombre
            empleado.puesto = puesto
            empleado.save()
        elif nombre and puesto: # Creando
            Empleado.objects.create(nombre_apellido=nombre, puesto=puesto)

        return redirect('gestionar_empleados')

    empleados = Empleado.objects.all()
    return render(request, 'inventario/gestionar_empleados.html', {'empleados': empleados})

# inventario/views.py
# inventario/views.py

@login_required
@permission_required('inventario.change_horario', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def guardar_horario(request):
    if request.method == 'POST':
        empleado_id = request.POST.get('empleado_id')
        fecha_str = request.POST.get('fecha')
        texto_horario = request.POST.get('texto_horario', '').strip() # Usamos .strip() para limpiar espacios
        color = request.POST.get('color')
        nota = request.POST.get('nota')
        fecha = parse_date(fecha_str)

        # Verificación inicial: si no hay empleado o fecha, no podemos hacer nada
        if not (empleado_id and fecha):
            # Podríamos redirigir a una página de error, pero por ahora volvemos a la principal.
            return redirect('vista_horarios')

        empleado = get_object_or_404(Empleado, id=empleado_id)
        horario_anterior = Horario.objects.filter(empleado=empleado, fecha=fecha).first()
        
        accion = None
        detalle = None

        # Lógica para guardar, borrar y definir la acción
        if not texto_horario: # Si el campo de texto está vacío
            if horario_anterior: # Y había un horario guardado previamente
                horario_anterior.delete()
                accion = 'Eliminación'
                detalle = f"Se eliminó el horario de '{empleado.nombre_apellido}' para la fecha {fecha.strftime('%d/%m/%Y')}."
        else: # Si el campo de texto tiene contenido
            horario_nuevo, created = Horario.objects.update_or_create(
                empleado=empleado, fecha=fecha,
                defaults={'texto_horario': texto_horario, 'color': color, 'nota': nota}
            )
            if created:
                accion = 'Creación'
                detalle = f"Se creó el horario para '{empleado.nombre_apellido}' el {fecha.strftime('%d/%m/%Y')}: '{texto_horario}'."
            else:
                accion = 'Modificación'
                detalle = f"Se modificó el horario de '{empleado.nombre_apellido}' para el {fecha.strftime('%d/%m/%Y')}: nuevo valor '{texto_horario}'."

        # Lógica de registro de cambios: solo si hubo una acción
        if accion and request.user.groups.filter(name='Referentes').exists():
            LogHorario.objects.create(usuario=request.user, accion=accion, detalle=detalle)
        
        # Redirigimos a la vista mensual, ya que siempre tenemos una 'fecha' válida en este punto
        return redirect('vista_horarios_mensual', year=fecha.year, month=fecha.month)
        
    return redirect('vista_horarios')


@login_required
@permission_required('inventario.delete_empleado', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def eliminar_empleado(request, empleado_id):
    empleado = get_object_or_404(Empleado, id=empleado_id)
    if request.method == 'POST':
        empleado.delete()
    return redirect('gestionar_empleados')

# apartado de consumos
@login_required
@permission_required('inventario.view_salida', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def vista_consumos(request):
    productos = Producto.objects.all().order_by('nombre')
    sectores = Salida.SECTOR_CHOICES

    # --- Lógica de la tabla (sin cambios) ---
    consumos = Salida.objects.values('producto__nombre', 'sector').annotate(total_consumido=Sum('cantidad')).order_by('producto__nombre', 'sector')
    consumos_data = {}
    for consumo in consumos:
        producto_nombre = consumo['producto__nombre']
        sector = consumo['sector']
        total = consumo['total_consumido']
        if producto_nombre not in consumos_data:
            consumos_data[producto_nombre] = {}
        consumos_data[producto_nombre][sector] = total

    totales_por_sector = {}
    for sector_code, sector_name in sectores:
        total = Salida.objects.filter(sector=sector_code).aggregate(Sum('cantidad'))['cantidad__sum']
        totales_por_sector[sector_code] = total or 0

    # --- vvv NUEVA LÓGICA PARA LOS GRÁFICOS vvv ---
    # Preparamos las etiquetas (nombres de los sectores) y los datos (totales)
    chart_labels = [name for code, name in sectores]
    chart_data = [totales_por_sector.get(code, 0) for code, name in sectores]

    context = {
        'productos': productos,
        'sectores': sectores,
        'consumos_data': consumos_data,
        'totales_por_sector': totales_por_sector,
        'chart_labels': json.dumps(chart_labels), # Convertimos a JSON para JavaScript
        'chart_data': json.dumps(chart_data),   # Convertimos a JSON para JavaScript
    }
    return render(request, 'inventario/vista_consumos.html', context)



@login_required
@permission_required('inventario.view_loghorario', raise_exception=True)
def vista_log_horarios(request):
    log_list = LogHorario.objects.all()
    paginator = Paginator(log_list, 25) # Muestra 25 registros por página

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'inventario/log_horarios.html', {'page_obj': page_obj})

#incidencias 
@login_required
@permission_required('inventario.view_incidencia', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def listar_incidencias(request):
    incidencias = Incidencia.objects.all()
    return render(request, 'inventario/incidencia_list.html', {'incidencias': incidencias})

@login_required
@permission_required('inventario.add_incidencia', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def crear_incidencia(request):
    if request.method == 'POST':
        form = IncidenciaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_incidencias')
    else:
        form = IncidenciaForm()
    return render(request, 'inventario/incidencia_form.html', {'form': form, 'accion': 'Registrar'})

@login_required
@permission_required('inventario.change_incidencia', raise_exception=True)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editar_incidencia(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, id=incidencia_id)
    if request.method == 'POST':
        form = IncidenciaForm(request.POST, instance=incidencia)
        if form.is_valid():
            form.save()
            return redirect('listar_incidencias')
    else:
        form = IncidenciaForm(instance=incidencia)
    return render(request, 'inventario/incidencia_form.html', {'form': form, 'accion': 'Editar'})

@login_required
@permission_required('inventario.delete_incidencia', raise_exception=True)
def eliminar_incidencia(request, incidencia_id):
    incidencia = get_object_or_404(Incidencia, id=incidencia_id)
    if request.method == 'POST':
        incidencia.delete()
    return redirect('listar_incidencias')

