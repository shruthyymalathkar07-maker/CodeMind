const rawBase = (import.meta.env.VITE_API_URL || "/api").trim().replace(/\/+$/, "");
const BASE = rawBase.endsWith("/api") ? rawBase : `${rawBase}/api`;
export const tokenStore = {
  get: () => localStorage.getItem("cm_token"),
  set: (t) => localStorage.setItem("cm_token", t),
  clear: () => localStorage.removeItem("cm_token"),
};
async function req(path, { method = "GET", body, timeoutMs = 45000 } = {}) {
  const t = tokenStore.get();
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  let res;
  try {
    res = await fetch(BASE + path, {
      method,
      headers: { "Content-Type": "application/json", ...(t ? { Authorization: `Bearer ${t}` } : {}) },
      body: body ? JSON.stringify(body) : undefined,
      signal: ctrl.signal,
    });
  } catch (e) {
    if (e.name === "AbortError") throw new Error("Request timed out — please try again.");
    throw e;
  } finally {
    clearTimeout(timer);
  }
  if (res.status === 401 && !path.startsWith("/auth/login")) {
    tokenStore.clear();
    window.dispatchEvent(new Event("cm-logout"));
    throw new Error("Session expired");
  }
  if (!res.ok) {
    let d = "Request failed";
    try { d = (await res.json()).detail || d; } catch {}
    throw new Error(typeof d === "string" ? d : JSON.stringify(d));
  }
  return res.json();
}
export const api = {
  login: (username, password) => req("/auth/login", { method: "POST", body: { username, password } }),
  me: () => req("/auth/me"),
  setupStatus: () => req("/auth/setup-status"),
  setup: (username, password, secret_code) => req("/auth/setup", { method: "POST", body: { username, password, secret_code } }),
  verifyCode: (secret_code) => req("/auth/owner/verify", { method: "POST", body: { secret_code } }),
  ownerUpdate: (secret_code, new_username, new_password) => req("/auth/owner/update", { method: "POST", body: { secret_code, new_username: new_username || null, new_password: new_password || null } }),
  connectRepo: (url) => req("/repos/connect", { method: "POST", body: { url } }),
  currentRepo: () => req("/repos/current"),
  repos: () => req("/repos"),
  indexStatus: (id) => req(`/repos/${id}/index-status`),
  reindex: (id) => req(`/repos/${id}/index`, { method: "POST" }),
  tree: (id) => req(`/repos/${id}/tree`),
  file: (id, path) => req(`/repos/${id}/file?path=${encodeURIComponent(path)}`),
  chat: (repo_id, question, history = []) => req("/chat", { method: "POST", body: { repo_id, question, history } }),
  search: (repo_id, query) => req("/search", { method: "POST", body: { repo_id, query } }),
  dashboard: (id) => req(`/dashboard/${id}`),
};
