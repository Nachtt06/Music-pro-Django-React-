const API_BASE = 'http://127.0.0.1:8000/api/v0';

export function interpretarErrorHttp(status, data) {
  if (status === 400) {
    return `Datos inválidos (400): ${JSON.stringify(data)}`;
  }
  if (status === 401) {
    return 'Sesión expirada o credenciales incorrectas (401). Inicia sesión nuevamente.';
  }
  if (status === 403) {
    return 'Acceso denegado (403): No tienes permisos para esta acción.';
  }
  if (status === 404) {
    return 'El producto solicitado no existe (404).';
  }
  if (status >= 500) {
    return 'Error interno del servidor Django (500). Intenta más tarde.';
  }
  return `Error HTTP ${status}`;
}

export async function loginJwt(username, password) {
  const resp = await fetch(`${API_BASE}/auth/login/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw { status: resp.status, message: interpretarErrorHttp(resp.status, data) };
  }
  localStorage.setItem('access_token', data.access);
  localStorage.setItem('refresh_token', data.refresh);
  return data;
}

export async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem('access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const resp = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (resp.status === 204) {
    return null;
  }

  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    if (resp.status === 401) {
      localStorage.removeItem('access_token');
    }
    throw { status: resp.status, message: interpretarErrorHttp(resp.status, data) };
  }
  return data;
}
