// api.js
export const API_URL = "http://127.0.0.1:5000";

export async function apiFetch(endpoint, options = {}) {
  if (!endpoint.startsWith("/")) {
    endpoint = "/" + endpoint;
  }
  if (endpoint.startsWith("/productos") && !endpoint.endsWith("/")) {
    endpoint += "/";
  }
  const token = localStorage.getItem("token");
  const headers = {
    "Content-Type": "application/json",...(options.headers || {}),};
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const resp = await fetch(`${API_URL}${endpoint}`, { ...options, headers });
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.msg || "Error en la API");
  return data;
}
