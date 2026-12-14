from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Rol, UsuarioSistema, Categoria, Proveedor, Producto, Cliente, Venta, DetalleVenta

class Command(BaseCommand):
    help = 'Pobla la base de datos de MusicPro con usuarios, productos, ventas y datos de integración'

    def handle(self, *args, **kwargs):
        rol_admin, _ = Rol.objects.get_or_create(nombre='admin')
        rol_cliente, _ = Rol.objects.get_or_create(nombre='cliente')

        UsuarioSistema.objects.get_or_create(
            nombre='admin',
            defaults={'email': 'admin@musicpro.cl', 'password': '123', 'rol': rol_admin, 'activo': True}
        )
        UsuarioSistema.objects.get_or_create(
            nombre='cliente1',
            defaults={'email': 'cliente@musicpro.cl', 'password': '123', 'rol': rol_cliente, 'activo': True}
        )

        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@musicpro.cl', '123')
        if not User.objects.filter(username='transporte_api').exists():
            User.objects.create_user('transporte_api', 'transporte@inacap.cl', 'Transporte2026!')

        cat_cuerdas, _ = Categoria.objects.get_or_create(nombre='Guitarras y Bajos')
        cat_teclados, _ = Categoria.objects.get_or_create(nombre='Teclados y Pianos')
        cat_audio, _ = Categoria.objects.get_or_create(nombre='Audio Profesional')

        prov, _ = Proveedor.objects.get_or_create(nombre='Distribuidora Musical Sur', defaults={'contacto': 'ventas@musicalsur.cl'})

        productos_data = [
            ('PROD001', 'Guitarra Eléctrica Fender Stratocaster', 'Cuerpo de aliso, 3 cápsulas single-coil.', 650000, 12, cat_cuerdas),
            ('PROD002', 'Teclado Yamaha PSR-E373', '61 teclas sensibles al tacto, 622 voces.', 240000, 18, cat_teclados),
            ('PROD003', 'Interfaz de Audio Focusrite Scarlett 2i2', '2 entradas de micrófono/instrumento USB-C.', 185000, 25, cat_audio),
            ('PROD004', 'Bajo Eléctrico Ibanez GSR200', '4 cuerdas, ecualizador activo Phat II.', 290000, 9, cat_cuerdas),
            ('PROD005', 'Micrófono Condensador Audio-Technica AT2020', 'Patrón polar cardioide para estudio.', 120000, 30, cat_audio),
        ]

        objs_prod = []
        for sku, nombre, desc, precio, stock, cat in productos_data:
            p, _ = Producto.objects.get_or_create(
                sku=sku,
                defaults={'nombre': nombre, 'descripcion': desc, 'precio': precio, 'stock': stock, 'categoria': cat, 'proveedor': prov}
            )
            objs_prod.append(p)

        c1, _ = Cliente.objects.get_or_create(
            email='camila.rojas@correo.cl',
            defaults={'nombre': 'Camila Rojas', 'direccion': 'Av. Vicuña Mackenna 4917, San Joaquín', 'telefono': '+56981234567'}
        )
        c2, _ = Cliente.objects.get_or_create(
            email='diego.munoz@correo.cl',
            defaults={'nombre': 'Diego Muñoz', 'direccion': 'Av. Providencia 2124, Providencia', 'telefono': '+56987654321'}
        )

        if Venta.objects.count() == 0:
            v1 = Venta.objects.create(cliente=c1, total=650000, metodo_pago='Tarjeta Crédito', estado_pago='PAGADO', estado_despacho='PENDIENTE_RETIRO')
            DetalleVenta.objects.create(venta=v1, producto=objs_prod[0], cantidad=1, subtotal=650000)

            v2 = Venta.objects.create(cliente=c2, total=305000, metodo_pago='Transferencia', estado_pago='PAGADO', estado_despacho='PENDIENTE_RETIRO')
            DetalleVenta.objects.create(venta=v2, producto=objs_prod[2], cantidad=1, subtotal=185000)
            DetalleVenta.objects.create(venta=v2, producto=objs_prod[4], cantidad=1, subtotal=120000)

        self.stdout.write(self.style.SUCCESS("¡Base de datos MusicPro poblada exitosamente!"))
