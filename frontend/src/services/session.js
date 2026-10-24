// The sign-in token from the server (backend/services/sessions.py). Every
// request about the farmer carries it; when the server says it's no longer
// valid, AppContext signs the farmer out.

const TOKEN_KEY = "kk_token";
export const AUTH_EXPIRED_EVENT = "kk-auth-expired";

export function getToken() {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // Without storage the farmer signs in again next time.
  }
}

/** fetch() for the API: adds the token, and reports a rejected session. */
export async function authFetch(url, options = {}) {
  const token = getToken();
  const res = await fetch(url, {
    ...options,
    headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
  });
  if (res.status === 401 && token) window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
  return res;
}

/** A photo URL an <img> tag can load: the token goes in the query string. */
export function withToken(url) {
  const token = getToken();
  return token ? `${url}${url.includes("?") ? "&" : "?"}token=${encodeURIComponent(token)}` : url;
}
