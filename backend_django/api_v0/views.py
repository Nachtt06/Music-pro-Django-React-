from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.models import Producto, Categoria, Proveedor
from .serializers import ProductoSerializer


def _serializar_producto_manual(producto):
    return {
        'id': producto.id,
        'sku': producto.sku,
        'nombre': producto.nombre,
        'descripcion': producto.descripcion,
        'precio': producto.precio,
        'stock': producto.stock,
        'categoria': producto.categoria_id,
        'categoria_nombre': producto.categoria.nombre if producto.categoria else None,
        'proveedor': producto.proveedor_id,
        'proveedor_nombre': producto.proveedor.nombre if producto.proveedor else None,
    }


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def producto_view(request):
    if request.method == 'GET':
        productos = Producto.objects.select_related('categoria', 'proveedor').all().order_by('id')
        lista_productos = []
        for producto in productos:
            lista_productos.append(_serializar_producto_manual(producto))
        return Response(lista_productos, status=status.HTTP_200_OK)

    serializer = ProductoSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    datos = serializer.validated_data
    producto = Producto(
        sku=datos['sku'],
        nombre=datos['nombre'],
        descripcion=datos.get('descripcion', ''),
        precio=datos['precio'],
        stock=datos.get('stock', 0),
        categoria=datos.get('categoria'),
        proveedor=datos.get('proveedor'),
    )
    producto.save()
    return Response(_serializar_producto_manual(producto), status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def producto_detalle_view(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'GET':
        return Response(_serializar_producto_manual(producto), status=status.HTTP_200_OK)

    if request.method in ('PUT', 'PATCH'):
        es_parcial = request.method == 'PATCH'
        serializer = ProductoSerializer(producto, data=request.data, partial=es_parcial)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data
        if 'sku' in datos:
            producto.sku = datos['sku']
        if 'nombre' in datos:
            producto.nombre = datos['nombre']
        if 'descripcion' in datos:
            producto.descripcion = datos['descripcion']
        if 'precio' in datos:
            producto.precio = datos['precio']
        if 'stock' in datos:
            producto.stock = datos['stock']
        if 'categoria' in datos:
            producto.categoria = datos['categoria']
        if 'proveedor' in datos:
            producto.proveedor = datos['proveedor']

        producto.save()
        return Response(_serializar_producto_manual(producto), status=status.HTTP_200_OK)

    producto.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def auth_me_v0(request):
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'rol': 'admin' if (user.is_superuser or user.is_staff) else 'operador',
    }, status=status.HTTP_200_OK)
