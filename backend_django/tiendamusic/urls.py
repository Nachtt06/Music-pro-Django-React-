from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('api/v0/', include('api_v0.urls')),
    path('api/v1/', include('api_v1.urls')),
]
