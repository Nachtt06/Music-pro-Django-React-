import React, { useState, useEffect } from 'react';
import { loginJwt, apiFetch } from './api';

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('access_token') || '');
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('123');
  const [usuarioInfo, setUsuarioInfo] = useState(null);

  const [productos, setProductos] = useState([]);
  const [errorMsg, setErrorMsg] = useState('');
  const [okMsg, setOkMsg] = useState('');

  const [editId, setEditId] = useState(null);
  const [form, setForm] = useState({
    sku: '',
    nombre: '',
    descripcion: '',
    precio: '',
    stock: '',
  });

  const cargarDatos = async () => {
    try {
      setErrorMsg('');
      const [me, lista] = await Promise.all([
        apiFetch('/auth/me/'),
        apiFetch('/productos/'),
      ]);
      setUsuarioInfo(me);
      setProductos(lista);
    } catch (err) {
      setErrorMsg(err.message || 'No se pudo conectar con Django en http://127.0.0.1:8000');
      if (err.status === 401) setToken('');
    }
  };

  useEffect(() => {
    if (token) {
      cargarDatos();
    }
  }, [token]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    try {
      const data = await loginJwt(username, password);
      setToken(data.access);
      setOkMsg('Sesión iniciada correctamente con JWT.');
    } catch (err) {
      setErrorMsg(err.message || 'Error al iniciar sesión.');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setToken('');
    setUsuarioInfo(null);
    setProductos([]);
  };

  const handleGuardarProducto = async (e) => {
    e.preventDefault();
    setErrorMsg('');
    setOkMsg('');
    const payload = {
      sku: form.sku,
      nombre: form.nombre,
      descripcion: form.descripcion,
      precio: Number(form.precio),
      stock: Number(form.stock),
    };

    try {
      if (editId) {
        await apiFetch(`/productos/${editId}/`, {
          method: 'PUT',
          body: JSON.stringify(payload),
        });
        setOkMsg(`Producto #${editId} actualizado correctamente (PUT 200).`);
      } else {
        await apiFetch('/productos/', {
          method: 'POST',
          body: JSON.stringify(payload),
        });
        setOkMsg('Producto creado exitosamente en Django (POST 201).');
      }
      setEditId(null);
      setForm({ sku: '', nombre: '', descripcion: '', precio: '', stock: '' });
      cargarDatos();
    } catch (err) {
      setErrorMsg(err.message);
    }
  };

  const handleAjusteRapidoStock = async (p, nuevoStock) => {
    setErrorMsg('');
    setOkMsg('');
    try {
      await apiFetch(`/productos/${p.id}/`, {
        method: 'PATCH',
        body: JSON.stringify({ stock: Math.max(0, nuevoStock) }),
      });
      setOkMsg(`Stock de ${p.sku} actualizado parcialmente (PATCH 200).`);
      cargarDatos();
    } catch (err) {
      setErrorMsg(err.message);
    }
  };

  const handleEditar = (p) => {
    setEditId(p.id);
    setForm({
      sku: p.sku,
      nombre: p.nombre,
      descripcion: p.descripcion || '',
      precio: p.precio,
      stock: p.stock,
    });
  };

  const handleEliminar = async (id) => {
    setErrorMsg('');
    setOkMsg('');
    try {
      await apiFetch(`/productos/${id}/`, { method: 'DELETE' });
      setOkMsg(`Producto #${id} eliminado (DELETE 204).`);
      cargarDatos();
    } catch (err) {
      setErrorMsg(err.message);
    }
  };

  if (!token) {
    return (
      <div className="min-h-screen flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white p-8 rounded-xl shadow-md shadow-purple-900/5 border border-purple-200/80">
          <h1 className="text-2xl font-bold text-slate-900 mb-1">MusicPro React</h1>
          <p className="text-sm text-slate-500 mb-6">Autenticación JWT contra <code className="text-purple-700">/api/v0/auth/login/</code></p>

          {errorMsg && (
            <div className="mb-4 p-3 rounded bg-rose-50 border border-rose-300 text-rose-700 text-sm">
              {errorMsg}
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Usuario JWT</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full px-3 py-2 border border-purple-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Contraseña</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full px-3 py-2 border border-purple-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            <button type="submit" className="w-full bg-gradient-to-r from-purple-600 to-violet-600 hover:from-purple-700 hover:to-violet-700 text-white font-semibold py-2.5 rounded-lg shadow-sm transition">
              Obtener Token JWT e Ingresar
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto p-6">
      <header className="bg-gradient-to-r from-[#1e1035] via-[#2b174d] to-[#3b1d6e] text-white p-4 rounded-xl flex justify-between items-center mb-6 shadow-lg">
        <div>
          <h1 className="text-xl font-bold text-purple-300">MusicPro — Frontend React (/api/v0/)</h1>
          <p className="text-xs text-purple-100/80">
            Conectado como: <strong>{usuarioInfo?.username || 'admin'}</strong> (Rol: {usuarioInfo?.rol || 'admin'} · Bearer JWT activo)
          </p>
        </div>
        <button onClick={handleLogout} className="bg-rose-600 hover:bg-rose-700 px-3 py-1.5 rounded text-sm font-medium">
          Cerrar Sesión
        </button>
      </header>

      {errorMsg && (
        <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-300 text-rose-800 text-sm">
          {errorMsg}
        </div>
      )}
      {okMsg && (
        <div className="mb-4 p-3 rounded-lg bg-purple-100/80 border border-purple-300 text-purple-900 text-sm">
          {okMsg}
        </div>
      )}

      <div className="bg-white p-6 rounded-xl shadow-sm shadow-purple-900/5 border border-purple-200/80 mb-6">
        <h2 className="font-bold text-lg mb-4 text-slate-900">
          {editId ? `Editar Producto #${editId} (PUT)` : 'Registrar Nuevo Producto (POST)'}
        </h2>
        <form onSubmit={handleGuardarProducto} className="grid grid-cols-1 md:grid-cols-5 gap-3">
          <input
            type="text"
            placeholder="SKU (ej: PROD010)"
            value={form.sku}
            onChange={(e) => setForm({ ...form, sku: e.target.value })}
            required
            className="px-3 py-2 border border-purple-200 rounded-lg text-sm"
          />
          <input
            type="text"
            placeholder="Nombre producto"
            value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })}
            required
            className="px-3 py-2 border border-purple-200 rounded-lg text-sm md:col-span-2"
          />
          <input
            type="number"
            placeholder="Precio"
            value={form.precio}
            onChange={(e) => setForm({ ...form, precio: e.target.value })}
            required
            className="px-3 py-2 border border-purple-200 rounded-lg text-sm"
          />
          <input
            type="number"
            placeholder="Stock"
            value={form.stock}
            onChange={(e) => setForm({ ...form, stock: e.target.value })}
            required
            className="px-3 py-2 border border-purple-200 rounded-lg text-sm"
          />
          <input
            type="text"
            placeholder="Descripción breve"
            value={form.descripcion}
            onChange={(e) => setForm({ ...form, descripcion: e.target.value })}
            className="px-3 py-2 border border-purple-200 rounded-lg text-sm md:col-span-3"
          />
          <div className="md:col-span-2 flex gap-2">
            <button type="submit" className="flex-1 bg-gradient-to-r from-purple-600 to-violet-600 hover:from-purple-700 hover:to-violet-700 text-white py-2 rounded-lg text-sm font-semibold">
              {editId ? 'Actualizar (PUT)' : 'Crear Producto (POST)'}
            </button>
            {editId && (
              <button
                type="button"
                onClick={() => {
                  setEditId(null);
                  setForm({ sku: '', nombre: '', descripcion: '', precio: '', stock: '' });
                }}
                className="px-3 py-2 bg-purple-100 text-purple-900 rounded-lg text-sm"
              >
                Cancelar
              </button>
            )}
          </div>
        </form>
      </div>

      <div className="bg-white rounded-xl shadow-sm shadow-purple-900/5 border border-purple-200/80 overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-purple-50/80 border-b border-purple-200 text-purple-900">
            <tr>
              <th className="py-3 px-4">ID</th>
              <th className="py-3 px-4">SKU</th>
              <th className="py-3 px-4">Nombre</th>
              <th className="py-3 px-4">Precio</th>
              <th className="py-3 px-4">Stock (PATCH)</th>
              <th className="py-3 px-4 text-right">Acciones</th>
            </tr>
          </thead>
          <tbody>
            {productos.map((p) => (
              <tr key={p.id} className="border-b border-purple-100 hover:bg-purple-50/40">
                <td className="py-3 px-4">{p.id}</td>
                <td className="py-3 px-4 font-mono text-xs text-purple-700">{p.sku}</td>
                <td className="py-3 px-4 font-medium">{p.nombre}</td>
                <td className="py-3 px-4">${p.precio}</td>
                <td className="py-3 px-4">
                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => handleAjusteRapidoStock(p, p.stock - 1)}
                      className="px-2 py-0.5 bg-purple-100 hover:bg-purple-200 text-purple-900 rounded text-xs font-bold"
                    >
                      -
                    </button>
                    <span className="font-semibold px-1">{p.stock}</span>
                    <button
                      onClick={() => handleAjusteRapidoStock(p, p.stock + 1)}
                      className="px-2 py-0.5 bg-purple-100 hover:bg-purple-200 text-purple-900 rounded text-xs font-bold"
                    >
                      +
                    </button>
                  </div>
                </td>
                <td className="py-3 px-4 text-right space-x-2">
                  <button
                    onClick={() => handleEditar(p)}
                    className="bg-violet-600 hover:bg-violet-700 text-white px-2.5 py-1 rounded text-xs"
                  >
                    Editar
                  </button>
                  <button
                    onClick={() => handleEliminar(p.id)}
                    className="bg-rose-600 hover:bg-rose-700 text-white px-2.5 py-1 rounded text-xs"
                  >
                    Eliminar
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
