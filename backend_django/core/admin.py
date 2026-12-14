from django.contrib import admin
from .models import Rol, UsuarioSistema, Categoria, Proveedor, Producto, Cliente, Venta, DetalleVenta

admin.site.register(Rol)
admin.site.register(UsuarioSistema)
admin.site.register(Categoria)
admin.site.register(Proveedor)
admin.site.register(Producto)
admin.site.register(Cliente)
admin.site.register(Venta)
admin.site.register(DetalleVenta)
