const rawBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
export const API_BASE_URL = rawBaseUrl.replace(/\/+$/, "");
let csrfToken = null;

async function request(path, options = {}) {
  const method = options.method || "GET";
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && options.body !== undefined) headers.set("Content-Type", "application/json");
  headers.set("Accept", "application/json");
  if (!["GET", "HEAD", "OPTIONS"].includes(method) && csrfToken) headers.set("X-CSRF-Token", csrfToken);
  let response;
  try { response = await fetch(`${API_BASE_URL}${path}`, { ...options, method, headers, credentials: "include" }); }
  catch { throw new Error(`Unable to reach the API at ${API_BASE_URL}. Check that the backend is running.`); }
  if (!response.ok) {
    let message = `Request failed (${response.status}).`;
    try { const body = await response.json(); message = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail || body); } catch {}
    if (response.status === 401) { csrfToken = null; window.dispatchEvent(new Event("session-expired")); }
    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

export async function checkHealth() { return request("/health"); }
export async function currentUser() { const user = await request("/auth/me"); await refreshCsrf(); return user; }
async function refreshCsrf() { const data = await request("/auth/csrf"); csrfToken = data.csrf_token; return csrfToken; }
export async function authenticate(mode, email, password, full_name) { const user = await request(`/auth/${mode}`, { method: "POST", body: JSON.stringify({ email, password, ...(mode === "register" ? {full_name} : {}) }) }); await refreshCsrf(); return user; }
export async function logout() { try { await request("/auth/logout", { method: "POST" }); } finally { csrfToken = null; } }
export const listConversations = () => request("/conversations");
export const listDocuments = () => request("/conversations/documents");
export const getConversation = (id) => request(`/conversations/${encodeURIComponent(id)}`);
export const createConversation = (documentIds = []) => request("/conversations", { method: "POST", body: JSON.stringify({ document_ids: documentIds }) });
export const setConversationDocuments = (id, documentIds) => request(`/conversations/${encodeURIComponent(id)}/documents`, { method: "PUT", body: JSON.stringify({ document_ids: documentIds }) });
export const renameConversation = (id, title) => request(`/conversations/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ title }) });
export const deleteConversation = (id) => request(`/conversations/${encodeURIComponent(id)}`, { method: "DELETE" });
export const sendMessage = (id, question, topK = 3) => request(`/conversations/${encodeURIComponent(id)}/messages`, { method: "POST", body: JSON.stringify({ question, top_k: topK }) });

export function uploadDocument(file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest(); xhr.open("POST", `${API_BASE_URL}/upload`); xhr.withCredentials = true;
    if (csrfToken) xhr.setRequestHeader("X-CSRF-Token", csrfToken);
    xhr.upload.onprogress = e => { if (e.lengthComputable) onProgress?.(Math.round(e.loaded / e.total * 100)); };
    xhr.onload = () => { if (xhr.status >= 200 && xhr.status < 300) { try { resolve(JSON.parse(xhr.responseText)); } catch { reject(new Error("Invalid upload response.")); } }
      else { let msg = `Upload failed (${xhr.status}).`; try { msg = JSON.parse(xhr.responseText).detail || msg; } catch {} if (xhr.status === 401) { csrfToken = null; window.dispatchEvent(new Event("session-expired")); } reject(new Error(msg)); } };
    xhr.onerror = () => reject(new Error("Unable to connect to the upload API."));
    const data = new FormData(); data.append("file", file); xhr.send(data);
  });
}
