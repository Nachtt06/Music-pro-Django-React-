from rest_framework import serializers
from core.models import Venta, DetalleVenta

class DetalleVentaSerializer(serializers.ModelSerializer):
    producto_sku = serializers.CharField(source='producto.sku', read_only=True)
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model = DetalleVenta
        fields = ['producto_sku', 'producto_nombre', 'cantidad', 'subtotal']

class DespachoPendienteSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    cliente_direccion = serializers.CharField(source='cliente.direccion', read_only=True)
    cliente_telefono = serializers.CharField(source='cliente.telefono', read_only=True)
    detalles = DetalleVentaSerializer(many=True, read_only=True)

    class Meta:
        model = Venta
        fields = [
            'id',
            'cliente_nombre',
            'cliente_direccion',
            'cliente_telefono',
            'fecha',
            'total',
            'estado_pago',
            'estado_despacho',
            'codigo_envio_transporte',
            'detalles',
        ]
