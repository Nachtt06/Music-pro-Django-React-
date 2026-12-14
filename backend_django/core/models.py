from django.db import models

class Rol(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre

class UsuarioSistema(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} ({self.rol.nombre})"

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Proveedor(models.Model):
    nombre = models.CharField(max_length=120)
    contacto = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    sku = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    precio = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    proveedor = models.ForeignKey(Proveedor, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.sku} - {self.nombre}"

class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    email = models.EmailField()
    direccion = models.CharField(max_length=255)
    telefono = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.nombre

class Venta(models.Model):
    ESTADOS_PAGO = [
        ('PAGADO', 'Pagado'),
        ('PENDIENTE_PAGO', 'Pendiente de pago'),
    ]
    ESTADOS_DESPACHO = [
        ('PENDIENTE_RETIRO', 'Pendiente de retiro'),
        ('EN_RUTA', 'En ruta con Transporte'),
        ('ENTREGADO', 'Entregado al cliente'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.PositiveIntegerField(default=0)
    metodo_pago = models.CharField(max_length=50, default='Tarjeta Débito / Crédito')
    estado_pago = models.CharField(max_length=30, choices=ESTADOS_PAGO, default='PAGADO')
    estado_despacho = models.CharField(max_length=30, choices=ESTADOS_DESPACHO, default='PENDIENTE_RETIRO')
    codigo_envio_transporte = models.CharField(max_length=60, blank=True, null=True)
    vehiculo_asignado = models.CharField(max_length=60, blank=True, null=True)
    conductor_asignado = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Venta #{self.id} - {self.cliente.nombre} ({self.estado_despacho})"

class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, related_name='detalles', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    subtotal = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"
