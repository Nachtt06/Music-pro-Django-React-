import requests
from django.conf import settings


class TransporteClient:
    """Cliente HTTP para consumir los servicios del sistema MusicPro Transporte."""

    def __init__(self, base_url=None, username=None, password=None, bearer_token=None, login_path=None):
        cfg = settings.TRANSPORTE_API_CONFIG
        raw_url = (base_url or cfg['BASE_URL']).strip().rstrip('/')
        for suffix in ('/api/v1', '/api/v0'):
            if raw_url.endswith(suffix):
                raw_url = raw_url[:-len(suffix)]
        self.base_url = raw_url
        self.login_path = login_path or cfg.get('LOGIN_PATH', '/api/v0/auth/login/')
        self.username = username or cfg['USERNAME']
        self.password = password or cfg['PASSWORD']
        self.bearer_token = bearer_token if bearer_token is not None else cfg.get('BEARER_TOKEN', '')

    def obtener_token(self):
        # Intenta login JWT en /api/v0/auth/login/ con credenciales de Isidora
        try:
            url = f"{self.base_url}{self.login_path}"
            resp = requests.post(
                url,
                json={'username': self.username, 'password': self.password},
                timeout=5
            )
            resp.raise_for_status()
            access = resp.json().get('access')
            if access:
                return access
        except Exception:
            if self.bearer_token:
                return self.bearer_token
            raise
        if self.bearer_token:
            return self.bearer_token
        raise ValueError("No se obtuvo token JWT desde Transporte.")

    def _headers(self):
        token = self.obtener_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

    def listar_tarifas(self):
        try:
            url = f"{self.base_url}/api/v1/tarifas/"
            resp = requests.get(url, headers=self._headers(), timeout=5)
            data = resp.json() if resp.content else []
            return {'ok': resp.status_code == 200, 'status': resp.status_code, 'data': data}
        except Exception as exc:
            return {'ok': False, 'status': 503, 'error': str(exc), 'data': []}

    def listar_vehiculos_disponibles(self):
        # Mantiene compatibilidad llamando a /api/v1/tarifas/
        return self.listar_tarifas()

    def solicitar_envio(self, venta, destino_override=None, observaciones_override=None):
        payload = {
            'origen': 'Tienda MusicPro Central',
            'destino': destino_override or venta.cliente.direccion,
            'observaciones': observaciones_override or f"Despacho pedido desde Tienda MusicPro (VENTA-{venta.id})",
            'destinatario': venta.cliente.nombre,
            'telefono': venta.cliente.telefono,
            'referencia_pedido': f"VENTA-{venta.id}",
            'total_declarado': venta.total,
        }
        try:
            url = f"{self.base_url}/api/v1/solicitudes-envio/"
            resp = requests.post(url, json=payload, headers=self._headers(), timeout=5)
            data = resp.json() if resp.content else {}
            return {'ok': resp.status_code in (200, 201), 'status': resp.status_code, 'data': data}
        except Exception as exc:
            return {'ok': False, 'status': 503, 'error': str(exc), 'data': {}}

    def consultar_seguimiento_envio(self, envio_id):
        try:
            url = f"{self.base_url}/api/v1/envios/{envio_id}/seguimiento/"
            resp = requests.get(url, headers=self._headers(), timeout=5)
            data = resp.json() if resp.content else {}
            return {'ok': resp.status_code == 200, 'status': resp.status_code, 'data': data}
        except Exception as exc:
            return {'ok': False, 'status': 503, 'error': str(exc), 'data': {}}
