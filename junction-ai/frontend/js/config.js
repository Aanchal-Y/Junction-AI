/* Junction AI — config + API helpers + auth glue */

const API_BASE = "/api";
const TOKEN_KEY = "ja_token";
const USER_KEY = "ja_user";

const Auth = {
  get token() { return localStorage.getItem(TOKEN_KEY); },
  set token(v) { v ? localStorage.setItem(TOKEN_KEY, v) : localStorage.removeItem(TOKEN_KEY); },
  get user() {
    try { return JSON.parse(localStorage.getItem(USER_KEY) || "null"); }
    catch { return null; }
  },
  set user(u) { u ? localStorage.setItem(USER_KEY, JSON.stringify(u)) : localStorage.removeItem(USER_KEY); },

  login(token, user) {
    this.token = token;
    this.user = user;
  },
  logout() {
    this.token = null;
    this.user = null;
  },
  isAuthed() { return !!this.token; },
};

async function api(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth && Auth.token) headers["Authorization"] = `Bearer ${Auth.token}`;

  let res;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    throw new Error("Network error — backend reachable?");
  }

  let data = null;
  try { data = await res.json(); } catch {}

  if (res.status === 401 && auth) {
    Auth.logout();
    if (typeof Toast !== "undefined") Toast.error("Session expired");
    setTimeout(() => { window.location.href = "/login"; }, 800);
  }

  if (!res.ok) {
    const msg = (data && data.error) || `HTTP ${res.status}`;
    throw new Error(msg);
  }
  return data;
}

const API = {
  // Auth
  signup: (body) => api("/auth/signup", { method: "POST", body }),
  login: (body) => api("/auth/login", { method: "POST", body }),
  me: () => api("/auth/me", { auth: true }),
  verify: () => api("/auth/verify", { auth: true }),

  // Public
  config: () => api("/config"),

  // Traffic
  cities: () => api("/traffic/cities"),
  cityJunctions: (city) => api(`/traffic/${city}/junctions`),
  cityOverview: (city) => api(`/traffic/${city}/overview`),
  cityMetrics: (city) => api(`/traffic/${city}/metrics`),
  junction: (city, jid) => api(`/traffic/${city}/junction/${jid}`),
  junctionSnapshot: (city, jid) => api(`/traffic/${city}/junction/${jid}/snapshot`),
  emergency: (city, jid, payload) =>
    api(`/traffic/${city}/junction/${jid}/emergency`, { method: "POST", body: payload }),

  // User-specific (protected)
  savedLocations: () => api("/locations", { auth: true }),
  saveLocation: (body) => api("/locations", { method: "POST", body, auth: true }),
  deleteLocation: (id) => api(`/locations/${id}`, { method: "DELETE", auth: true }),
  recentSearches: () => api("/searches", { auth: true }),
  addSearch: (body) => api("/searches", { method: "POST", body, auth: true }),
  clearSearches: () => api("/searches/clear", { method: "POST", auth: true }),
};

function requireAuth() {
  if (!Auth.isAuthed()) {
    window.location.href = "/login?next=" + encodeURIComponent(window.location.pathname);
    return false;
  }
  return true;
}

function getInitials(name) {
  if (!name) return "??";
  const parts = name.trim().split(/\s+/);
  return (parts[0][0] + (parts[1] ? parts[1][0] : "")).toUpperCase();
}
