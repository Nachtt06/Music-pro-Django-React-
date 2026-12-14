import re
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q, Sum
from django.contrib import messages
from django.conf import settings
from .models import Producto, Categoria, Proveedor, UsuarioSistema, Cliente, Venta, DetalleVenta
from api_v1.services_transporte import TransporteClient

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        autenticado_django = request.user.is_authenticated
        tiene_sesion_propia = bool(request.session.get('usuario_id'))
        es_admin = (
            (autenticado_django and (request.user.is_superuser or request.user.is_staff))
            or request.session.get('rol') == 'admin'
        )
        if not (autenticado_django or tiene_sesion_propia) or not es_admin:
            messages.error(request, "Acceso restringido. Inicia sesión como administrador (admin / 123).")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def login_view(request):
    error = None
    if request.method == 'POST':
        usuario_input = (
            request.POST.get('usuario')
            or request.POST.get('email')
            or request.POST.get('username')
            or ''
        ).strip()
        password_input = (request.POST.get('password') or '').strip()

        user = authenticate(request, username=usuario_input, password=password_input)
        if user is not None:
            login(request, user)
            request.session['usuario_id'] = user.id
            request.session['usuario_nombre'] = user.username
            request.session['rol'] = 'admin' if (user.is_superuser or user.is_staff) else 'cliente'
            messages.success(request, f"Bienvenido {user.username}.")
            return redirect('home')

        try:
            usuario_sys = UsuarioSistema.objects.get(
                (Q(nombre=usuario_input) | Q(email=usuario_input)) &
                Q(password=password_input) &
                Q(activo=True)
            )
            request.session['usuario_id'] = usuario_sys.id
            request.session['usuario_nombre'] = usuario_sys.nombre
            request.session['rol'] = usuario_sys.rol.nombre.lower()
            messages.success(request, f"Bienvenido {usuario_sys.nombre}.")
            return redirect('home')
        except UsuarioSistema.DoesNotExist:
            error = "Usuario o contraseña incorrectos. Intente nuevamente."
    return render(request, 'login.html', {'error': error})

def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect('login')

def home(request):
    q = request.GET.get('q', '').strip()
    productos = Producto.objects.select_related('categoria').all().order_by('id')
    if q:
        productos = productos.filter(Q(nombre__icontains=q) | Q(sku__icontains=q))
    carrito = request.session.get('carrito', {})
    total_items = sum(carrito.values())
    return render(request, 'home.html', {
        'productos': productos,
        'q': q,
        'total_items': total_items,
    })

# -------------------- CARRITO Y PAGO EN TIENDA --------------------
def agregar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if producto.stock <= 0:
        messages.error(request, f"El producto {producto.nombre} no tiene stock disponible.")
        return redirect('home')

    carrito = request.session.get('carrito', {})
    pid = str(producto_id)
    cantidad_actual = carrito.get(pid, 0)
    if cantidad_actual + 1 > producto.stock:
        messages.error(request, f"Stock máximo alcanzado para {producto.nombre} ({producto.stock} unidades).")
    else:
        carrito[pid] = cantidad_actual + 1
        request.session['carrito'] = carrito
        messages.success(request, f"Se agregó '{producto.nombre}' al carrito.")
    return redirect('home')

def eliminar_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    pid = str(producto_id)
    if pid in carrito:
        del carrito[pid]
        request.session['carrito'] = carrito
        messages.success(request, "Producto eliminado del carrito.")
    return redirect('ver_carrito')

def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    items = []
    total = 0
    for pid, cantidad in carrito.items():
        prod = Producto.objects.filter(id=int(pid)).first()
        if prod:
            subtotal = prod.precio * cantidad
            total += subtotal
            items.append({'producto': prod, 'cantidad': cantidad, 'subtotal': subtotal})
    return render(request, 'carrito.html', {'items': items, 'total': total})

def procesar_pago(request):
    if request.method != 'POST':
        return redirect('ver_carrito')

    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, "Tu carrito está vacío.")
        return redirect('home')

    nombre = request.POST.get('nombre', '').strip()
    email = request.POST.get('email', '').strip()
    direccion = request.POST.get('direccion', '').strip()
    telefono = request.POST.get('telefono', '').strip()
    metodo_pago = request.POST.get('metodo_pago', 'Tarjeta Débito / Crédito').strip()

    if not nombre or not email or not direccion:
        messages.error(request, "Completa nombre, correo y dirección de despacho para pagar.")
        return redirect('ver_carrito')

    telefono_limpio = re.sub(r"\s+", "", telefono)
    if not re.fullmatch(r"\+?\d{8,15}", telefono_limpio):
        messages.error(request, "El teléfono debe contener solo números (8 a 15 dígitos, sin letras).")
        return redirect('ver_carrito')
    telefono = telefono_limpio

    cliente, _ = Cliente.objects.get_or_create(
        email=email,
        defaults={'nombre': nombre, 'direccion': direccion, 'telefono': telefono}
    )
    cliente.nombre = nombre
    cliente.direccion = direccion
    cliente.telefono = telefono
    cliente.save()

    total_venta = 0
    lineas = []
    for pid, cantidad in carrito.items():
        prod = get_object_or_404(Producto, id=int(pid))
        if prod.stock < cantidad:
            messages.error(request, f"Stock insuficiente para {prod.nombre}.")
            return redirect('ver_carrito')
        subtotal = prod.precio * cantidad
        total_venta += subtotal
        lineas.append((prod, cantidad, subtotal))

    venta = Venta.objects.create(
        cliente=cliente,
        total=total_venta,
        metodo_pago=metodo_pago,
        estado_pago='PAGADO',
        estado_despacho='PENDIENTE_RETIRO',
    )

    for prod, cantidad, subtotal in lineas:
        DetalleVenta.objects.create(
            venta=venta,
            producto=prod,
            cantidad=cantidad,
            subtotal=subtotal
        )
        prod.stock -= cantidad
        prod.save()

    request.session['carrito'] = {}
    messages.success(request, f"¡Pago aprobado! Orden #{venta.id} creada y lista para despacho.")
    return redirect('detalle_boleta', venta_id=venta.id)

def detalle_boleta(request, venta_id):
    venta = get_object_or_404(Venta, id=venta_id)
    detalles = venta.detalles.select_related('producto').all()
    return render(request, 'boleta.html', {'venta': venta, 'detalles': detalles})

# -------------------- CRUD INVENTARIO EN DJANGO (ADMIN) --------------------
@admin_required
def gestion_inventario(request):
    productos = Producto.objects.select_related('categoria', 'proveedor').all().order_by('id')
    categorias = Categoria.objects.all()
    proveedores = Proveedor.objects.all()
    stock_bajo = productos.filter(stock__lte=5).count()
    return render(request, 'inventario.html', {
        'productos': productos,
        'categorias': categorias,
        'proveedores': proveedores,
        'stock_bajo': stock_bajo,
    })

@admin_required
def crear_producto_web(request):
    if request.method == 'POST':
        sku = request.POST.get('sku', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()
        precio = int(request.POST.get('precio') or 0)
        stock = int(request.POST.get('stock') or 0)
        cat_id = request.POST.get('categoria') or None
        prov_id = request.POST.get('proveedor') or None

        if Producto.objects.filter(sku=sku).exists():
            messages.error(request, f"El SKU '{sku}' ya existe.")
            return redirect('gestion_inventario')

        Producto.objects.create(
            sku=sku,
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            stock=stock,
            categoria_id=cat_id,
            proveedor_id=prov_id,
        )
        messages.success(request, f"Producto '{nombre}' creado correctamente.")
    return redirect('gestion_inventario')

@admin_required
def editar_producto_web(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.sku = request.POST.get('sku', producto.sku).strip()
        producto.nombre = request.POST.get('nombre', producto.nombre).strip()
        producto.descripcion = request.POST.get('descripcion', producto.descripcion).strip()
        producto.precio = int(request.POST.get('precio') or producto.precio)
        producto.stock = int(request.POST.get('stock') or producto.stock)
        cat_id = request.POST.get('categoria')
        producto.categoria_id = cat_id if cat_id else None
        producto.save()
        messages.success(request, f"Producto #{producto.id} actualizado.")
        return redirect('gestion_inventario')
    categorias = Categoria.objects.all()
    return render(request, 'editar_producto.html', {'producto': producto, 'categorias': categorias})

@admin_required
def eliminar_producto_web(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f"Producto '{nombre}' eliminado del inventario.")
    return redirect('gestion_inventario')

# -------------------- REPORTES ORM --------------------
@admin_required
def reportes(request):
    total_productos = Producto.objects.count()
    stock_total = Producto.objects.aggregate(s=Sum('stock'))['s'] or 0
    total_ventas = Venta.objects.count()
    recaudacion_total = Venta.objects.aggregate(total=Sum('total'))['total'] or 0
    top_productos = (
        DetalleVenta.objects
        .values('producto__sku', 'producto__nombre')
        .annotate(total_unidades=Sum('cantidad'), ingreso_total=Sum('subtotal'))
        .order_by('-total_unidades')[:5]
    )
    ventas = Venta.objects.select_related('cliente').all().order_by('-fecha')
    return render(request, 'reportes.html', {
        'total_productos': total_productos,
        'stock_total': stock_total,
        'total_ventas': total_ventas,
        'recaudacion_total': recaudacion_total,
        'top_productos': top_productos,
        'ventas': ventas,
    })

# IP / URL base del servidor de Transporte de tu compañera
HOST_TRANSPORTE = "http://192.168.100.27:8000"

# -------------------- PANEL INTEGRACIÓN TRANSPORTE --------------------
@admin_required
def panel_integracion_transporte(request):
    transporte_url = HOST_TRANSPORTE
    if request.method == 'POST' and 'guardar_url' in request.POST:
        transporte_url = request.POST.get('transporte_url', '').strip() or HOST_TRANSPORTE
        request.session['transporte_url'] = transporte_url
        messages.success(request, f"URL de Transporte actualizada a: {transporte_url}")
    elif request.session.get('transporte_url'):
        transporte_url = request.session['transporte_url']

    client = TransporteClient(base_url=transporte_url)
    vehiculos_resp = None
    seguimiento_resp = None

    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'consultar_vehiculos':
            vehiculos_resp = client.listar_vehiculos_disponibles()
        elif accion == 'solicitar_envio':
            venta_id = request.POST.get('venta_id')
            venta = get_object_or_404(Venta, id=venta_id)
            res = client.solicitar_envio(venta)
            if res['ok']:
                envio_id = res['data'].get('envio_id') or res['data'].get('id') or f"ENV-{venta.id}"
                venta.codigo_envio_transporte = str(envio_id)
                venta.estado_despacho = 'EN_RUTA'
                venta.save()
                messages.success(request, f"Envío solicitado en Transporte. Código asignado: {envio_id}")
            else:
                messages.error(request, f"Error al solicitar envío en Transporte: {res.get('error') or res.get('data')}")
        elif accion == 'consultar_seguimiento':
            envio_id = request.POST.get('envio_id')
            seguimiento_resp = client.consultar_seguimiento_envio(envio_id)

    ventas = Venta.objects.select_related('cliente').all().order_by('-fecha')
    return render(request, 'integracion_transporte.html', {
        'transporte_url': transporte_url,
        'ventas': ventas,
        'vehiculos_resp': vehiculos_resp,
        'seguimiento_resp': seguimiento_resp,
    })
