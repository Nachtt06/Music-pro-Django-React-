from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path('auth/login/', TokenObtainPairView.as_view(), name='api_v1_token_obtain'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api_v1_token_refresh'),

    path('despachos-pendientes/', views.despachos_pendientes, name='api_v1_despachos_pendientes'),
    path('confirmaciones-retiro/', views.confirmacion_retiro, name='api_v1_confirmacion_retiro'),
    path('confirmaciones-entrega/', views.confirmacion_entrega, name='api_v1_confirmacion_entrega'),

    path('transporte/vehiculos/', views.cliente_vehiculos_transporte, name='cliente_vehiculos_transporte'),
    path('transporte/solicitar-envio/<int:venta_id>/', views.cliente_solicitar_envio_transporte, name='cliente_solicitar_envio'),
    path('transporte/seguimiento/<str:envio_id>/', views.cliente_seguimiento_transporte, name='cliente_seguimiento'),
]
