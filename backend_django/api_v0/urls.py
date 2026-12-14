from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import producto_view, producto_detalle_view, auth_me_v0

urlpatterns = [
    path('auth/login/', TokenObtainPairView.as_view(), name='api_v0_token_obtain'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api_v0_token_refresh'),
    path('auth/me/', auth_me_v0, name='api_v0_auth_me'),
    path('productos/', producto_view, name='api_v0_productos'),
    path('productos/<int:pk>/', producto_detalle_view, name='api_v0_producto_detalle'),
]
