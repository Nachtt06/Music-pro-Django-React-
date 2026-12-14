from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Carrito y Pago de la Tienda
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_carrito, name='agregar_carrito'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_carrito, name='eliminar_carrito'),
    path('checkout/pagar/', views.procesar_pago, name='procesar_pago'),
    path('boleta/<int:venta_id>/', views.detalle_boleta, name='detalle_boleta'),

    # CRUD de Productos e Inventario en Django (Admin)
    path('inventario/', views.gestion_inventario, name='gestion_inventario'),
    path('inventario/crear/', views.crear_producto_web, name='crear_producto_web'),
    path('inventario/editar/<int:producto_id>/', views.editar_producto_web, name='editar_producto_web'),
    path('inventario/eliminar/<int:producto_id>/', views.eliminar_producto_web, name='eliminar_producto_web'),

    # Reportes ORM e Integración Transporte
    path('reportes/', views.reportes, name='reportes'),
    path('integracion-transporte/', views.panel_integracion_transporte, name='integracion_transporte'),
]
