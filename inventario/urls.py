# inventario/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # --- CAMBIOS PRINCIPALES PARA LA REDIRECCIÓN POR ROLES ---
    # 1. La ruta principal ahora es el redirector inteligente
    path('', views.login_redirect_view, name='login_redirect'),
    # 2. La tabla de inventario ahora vive en /inventario/
    path('inventario/', views.inventario_automatico, name='inventario_automatico'),

    # --- RESTO DE LAS URLS (SIN CAMBIOS) ---
    path('producto/crear/', views.crear_producto, name='crear_producto'),
    path('producto/<int:producto_id>/editar/', views.editar_producto, name='editar_producto'),
    path('producto/<int:producto_id>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    
    path('entrada/registrar/', views.registrar_entrada, name='registrar_entrada'),
    path('salida/registrar/', views.registrar_salida, name='registrar_salida'),
    path('registros/', views.registro_movimientos, name='registro_movimientos'),
    
    path('entrada/<int:entrada_id>/editar/', views.editar_entrada, name='editar_entrada'),
    path('salida/<int:salida_id>/editar/', views.editar_salida, name='editar_salida'),
    path('entrada/<int:entrada_id>/eliminar/', views.eliminar_entrada, name='eliminar_entrada'),
    path('salida/<int:salida_id>/eliminar/', views.eliminar_salida, name='eliminar_salida'),
    
    path('rq/solicitar/', views.crear_solicitud_rq, name='crear_solicitud_rq'),
    path('rq/registros/', views.registro_solicitudes_rq, name='registro_solicitudes_rq'),
    path('rq/<int:solicitud_id>/editar/', views.editar_solicitud_rq, name='editar_solicitud_rq'),
    path('rq/<int:solicitud_id>/eliminar/', views.eliminar_solicitud_rq, name='eliminar_solicitud_rq'),

    path('cronograma/', views.vista_cronograma_mensual, name='vista_cronograma'),
    path('cronograma/<int:year>/<int:month>/', views.vista_cronograma_mensual, name='vista_cronograma_mensual'),
    path('cronograma/asignar/', views.gestionar_asignacion, name='gestionar_asignacion'),
    path('cronograma/actividades/', views.gestionar_actividades, name='gestionar_actividades'),
    path('cronograma/actividades/eliminar/<int:actividad_id>/', views.eliminar_actividad, name='eliminar_actividad'),

    path('horarios/', views.vista_horarios_mensual, name='vista_horarios'),
    path('horarios/<int:year>/<int:month>/', views.vista_horarios_mensual, name='vista_horarios_mensual'),
    path('horarios/empleados/', views.gestionar_empleados, name='gestionar_empleados'),
    path('horarios/empleados/eliminar/<int:empleado_id>/', views.eliminar_empleado, name='eliminar_empleado'),
    path('horarios/guardar/', views.guardar_horario, name='guardar_horario'),

    path('consumos/', views.vista_consumos, name='vista_consumos'),

    #logout
    path('logout/', views.custom_logout_view, name='custom_logout'),

    # log horarios
    path('auditoria/horarios/', views.vista_log_horarios, name='vista_log_horarios'),

    # incidencias
    path('incidencias/', views.listar_incidencias, name='listar_incidencias'),
    path('incidencias/crear/', views.crear_incidencia, name='crear_incidencia'),
    path('incidencias/editar/<int:incidencia_id>/', views.editar_incidencia, name='editar_incidencia'),
    path('incidencias/eliminar/<int:incidencia_id>/', views.eliminar_incidencia, name='eliminar_incidencia'),
]