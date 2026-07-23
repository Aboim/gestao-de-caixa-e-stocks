const BASE_URL = '';

function getToken() {
  return localStorage.getItem('token');
}

function setToken(token) {
  localStorage.setItem('token', token);
}

function clearToken() {
  localStorage.removeItem('token');
}

function authHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
      ...options.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Erro ${res.status}`);
  }
  return res.json();
}

export async function login(username, password) {
  const data = await request('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
    headers: { 'Content-Type': 'application/json' },
  });
  setToken(data.access_token);
  return data;
}

export function logout() {
  clearToken();
}

export function isAuthenticated() {
  return !!getToken();
}

export async function getProducts() {
  return request('/items/');
}

export async function createProduct(data) {
  return request('/items/', {
    method: 'POST',
    body: JSON.stringify({
      ProductName: data.name,
      unitPrice: parseFloat(data.price),
      Stock: parseInt(data.stock, 10),
    }),
  });
}

export async function updateProduct(id, data) {
  const body = {};
  if (data.name !== undefined) body.ProductName = data.name;
  if (data.price !== undefined) body.unitPrice = parseFloat(data.price);
  if (data.stock !== undefined) body.Stock = parseInt(data.stock, 10);
  return request(`/items/${id}`, { method: 'PATCH', body: JSON.stringify(body) });
}

export async function deleteProduct(id) {
  return request(`/items/${id}`, { method: 'DELETE' });
}

export async function getSales() {
  return request('/sales/');
}

export async function createSale(lines) {
  return request('/sales/', {
    method: 'POST',
    body: JSON.stringify({
      lines: lines.map((l) => ({
        ProductItem: parseInt(l.product_id, 10),
        Quantity: parseInt(l.quantity, 10),
      })),
    }),
  });
}

export async function getReturns() {
  return request('/returns/');
}

export async function createReturn(data) {
  return request('/returns/', {
    method: 'POST',
    body: JSON.stringify({
      SaleId: data.sale_id != null ? parseInt(data.sale_id, 10) : null,
      ProductItem: parseInt(data.product_id, 10),
      Quantity: parseInt(data.quantity, 10),
      Reason: data.reason,
    }),
  });
}

export async function getDashboardSummary() {
  return request('/dashboard/summary');
}
