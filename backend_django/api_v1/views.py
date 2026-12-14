from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.models import Venta
from .serializers import DespachoPendienteSerializer
from .services_transporte import TransporteClient

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def despachos_pendientes(request):
    ventas = Venta.objects.filter(estado_despacho='PENDIENTE_RETIRO').order_by('-fecha')
    serializer = DespachoPendienteSerializer(ventas, many=True)
    return Response({
        'sistema_proveedor': 'Tienda MusicPro',
        'total_pendientes': ventas.count(),
        'despachos': serializer.data
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirmacion_retiro(request):
    venta_id = request.data.get('venta_id')
    vehiculo = request.data.get('vehiculo', 'No informado')
    conductor = request.data.get('conductor', 'No informado')
    codigo_envio = request.data.get('codigo_envio')

    if not venta_id:
        return Response({'error': 'El campo venta_id es obligatorio.'}, status=status.HTTP_400_BAD_REQUEST)

    venta = get_object_or_404(Venta, id=venta_id)
    venta.estado_despacho = 'EN_RUTA'
    venta.vehiculo_asignado = vehiculo
    venta.conductor_asignado = conductor
    if codigo_envio:
        venta.codigo_envio_transporte = str(codigo_envio)
    venta.save()

    return Response({
        'mensaje': 'Retiro confirmado correctamente en Tienda MusicPro.',
        'venta_id': venta.id,
        'estado_despacho': venta.estado_despacho,
        'vehiculo': venta.vehiculo_asignado,
        'conductor': venta.conductor_asignado,
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirmacion_entrega(request):
    venta_id = request.data.get('venta_id')
    if not venta_id:
        return Response({'error': 'El campo venta_id es obligatorio.'}, status=status.HTTP_400_BAD_REQUEST)

    venta = get_object_or_404(Venta, id=venta_id)
    venta.estado_despacho = 'ENTREGADO'
    venta.save()

    return Response({
        'mensaje': 'Entrega final registrada en Tienda MusicPro.',
        'venta_id': venta.id,
        'estado_despacho': venta.estado_despacho,
    }, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cliente_vehiculos_transporte(request):
    base_url = request.query_params.get('url')
    client = TransporteClient(base_url=base_url)
    resultado = client.listar_vehiculos_disponibles()
    return Response(resultado, status=resultado['status'] if resultado['ok'] else status.HTTP_502_BAD_GATEWAY)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cliente_solicitar_envio_transporte(request, venta_id):
    venta = get_object_or_404(Venta, id=venta_id)
    base_url = request.data.get('url')
    client = TransporteClient(base_url=base_url)
    resultado = client.solicitar_envio(venta)

    if resultado['ok']:
        envio_id = resultado['data'].get('id') or resultado['data'].get('envio_id') or f"ENV-{venta.id}"
        venta.codigo_envio_transporte = str(envio_id)
        venta.estado_despacho = 'EN_RUTA'
        venta.save()
        return Response({
            'mensaje': 'Solicitud de envío creada en Transporte y vinculada a la venta.',
            'venta_id': venta.id,
            'codigo_envio_transporte': venta.codigo_envio_transporte,
            'respuesta_transporte': resultado['data'],
        }, status=status.HTTP_201_CREATED)

    return Response(resultado, status=status.HTTP_502_BAD_GATEWAY)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cliente_seguimiento_transporte(request, envio_id):
    base_url = request.query_params.get('url')
    client = TransporteClient(base_url=base_url)
    resultado = client.consultar_seguimiento_envio(envio_id)
    return Response(resultado, status=resultado['status'] if resultado['ok'] else status.HTTP_502_BAD_GATEWAY)
