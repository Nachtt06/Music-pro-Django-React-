# MusicPro — Documentación Completa y Actualizada (Evaluación 4: API RESTful /api/v0/ y /api/v1/ + React)

## 1. Resumen del Proyecto e Integración Bidireccional
El proyecto **MusicPro** integra un backend en **Django + Django REST Framework + SimpleJWT**, un frontend en **React + Vite + Tailwind CSS** y una integración bidireccional con el sistema **MusicPro Transporte** desarrollado por **Isidora**.

* **Tienda / Proveedor (MusicPro — Ignacia):** Expone APIs en `/api/v0/` (gestión interna de productos y autenticación JWT) y `/api/v1/` (despachos pendientes, confirmación de retiro y confirmación de entrega), además del panel web en `/integracion-transporte/`.
* **Cliente / Transporte (Isidora):** Expone servicios en `http://192.168.100.27:8000` (login JWT en `/api/v0/auth/login/` con usuario `isidora` / `1234`, y endpoints `/api/v1/tarifas/`, `/api/v1/solicitudes-envio/` y `/api/v1/envios/<envio_id>/seguimiento/`).

---

## 2. Cómo Elegir la IP Correcta al Ejecutar `ipconfig`
Al cambiar de red (por ejemplo, al conectarse al Wi-Fi de INACAP), la dirección IPv4 puede cambiar:

1. Abre PowerShell o CMD y ejecuta `ipconfig`.
2. **No uses** adaptadores virtuales (como *Ethernet 2* de VirtualBox, ej. `192.168.56.1`) ni adaptadores VPN desconectados.
3. Busca la sección **`Adaptador de LAN inalámbrica Wi-Fi:`** (o el adaptador de red activa en la misma red local que el otro equipo) y toma el valor de **`Dirección IPv4`**.
4. Verifica que ambos equipos estén en la misma subred y que el servidor Django corra escuchando en todas las interfaces con `python manage.py runserver 0.0.0.0:8000`.

---

## 3. Credenciales y Rutas Configuradas

### Credenciales de Acceso
* **Web Django / Panel Admin (`core`):** `admin` / `123` (y cliente de prueba `cliente1` / `123`).
* **API JWT MusicPro (`/api/v0/auth/login/` y `/api/v1/auth/login/`):** `transporte_api` / `Transporte2026!` (y superusuario `admin` / `123`).
* **API JWT Transporte (Isidora):** usuario `isidora`, contraseña `1234`, URL base configurada en `v7`: `http://192.168.100.27:8000` (con token JWT de respaldo configurado en `TRANSPORTE_API_CONFIG['BEARER_TOKEN']`).

### Endpoints de MusicPro (Backend Django)
* **Autenticación JWT:** `POST /api/v0/auth/login/` y `POST /api/v1/auth/login/`
* **Productos (API interna v0):** `GET/POST /api/v0/productos/`, `GET/PUT/PATCH/DELETE /api/v0/productos/<id>/`, `GET /api/v0/auth/me/`
* **Integración con Transporte (API externa v1):**
  * `GET /api/v1/despachos-pendientes/`
  * `POST /api/v1/confirmaciones-retiro/`
  * `POST /api/v1/confirmaciones-entrega/`
* **Panel Web de Integración:** `/integracion-transporte/`

---

## 4. Puesta en Marcha Paso a Paso

### Base de Datos (MySQL con XAMPP y HeidiSQL)
1. Inicia **MySQL** en **XAMPP Control Panel** (puerto `3306`).
2. En **HeidiSQL**, conecta a `127.0.0.1` (`root`, sin clave, puerto `3306`) y verifica que exista la base de datos `musicpro_db` (si ya existe de versiones anteriores como `v4`, se conserva).

### Backend Django
```bash
cd backend_django
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_datos
python manage.py runserver 0.0.0.0:8000
```

### Frontend React
```bash
cd frontend_react
npm install
npm run dev
```
Se abre en `http://localhost:5173/`.

---

## 5. Código de Conexión para Compartir con Isidora
Reemplaza `<TU_IP_WIFI>` por tu `Dirección IPv4` actual del adaptador Wi-Fi obtenida con `ipconfig`:

```python
import requests

BASE_URL = "http://<TU_IP_WIFI>:8000/api/v1"

login_resp = requests.post(
    f"{BASE_URL}/auth/login/",
    json={"username": "transporte_api", "password": "Transporte2026!"},
    timeout=5,
)
login_resp.raise_for_status()
token = login_resp.json()["access"]

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

resp_pendientes = requests.get(f"{BASE_URL}/despachos-pendientes/", headers=headers, timeout=5)
print("Despachos pendientes:", resp_pendientes.status_code, resp_pendientes.json())

resp_retiro = requests.post(
    f"{BASE_URL}/confirmaciones-retiro/",
    json={
        "venta_id": 1,
        "vehiculo": "Furgón Transporte",
        "conductor": "Conductor Asignado",
        "codigo_envio": "ENV-1",
    },
    headers=headers,
    timeout=5,
)
print("Confirmación retiro:", resp_retiro.status_code, resp_retiro.json())

resp_entrega = requests.post(
    f"{BASE_URL}/confirmaciones-entrega/",
    json={"venta_id": 1},
    headers=headers,
    timeout=5,
)
print("Confirmación entrega:", resp_entrega.status_code, resp_entrega.json())
```

---

## 6. Guía Rápida de Diagnóstico si Falla la Conexión Mañana
* **Error de conexión / timeout (`502`/`503` o `ConnectionError`):** Confirma que ambos estén en la misma red Wi-Fi, que Django esté corriendo con `0.0.0.0:8000` (no solo `127.0.0.1:8000`) y que el firewall de Windows permita el puerto `8000`.
* **Error `401 Unauthorized`:** Verifica usuario/contraseña JWT o genera/actualiza el token Bearer vigente.
* **Error `404 Not Found`:** Revisa la URL base (sin `/api/v1` duplicado al construir rutas) y el prefijo `/api/v1/`.
