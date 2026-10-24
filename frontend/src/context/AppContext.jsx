import { createContext, useCallback, useContext, useState, useEffect } from "react";
import { api } from "../services/api";
import { AUTH_EXPIRED_EVENT, getToken, setToken } from "../services/session";

const AppContext = createContext(null);

export function AppProvider({ children }) {
  // Signed in only with a token: ids saved before tokens existed need a fresh sign-in.
  const [userId, setUserId] = useState(() => (getToken() ? localStorage.getItem("kk_user_id") : null));
  const [profile, setProfile] = useState(() => {
    const raw = localStorage.getItem("kk_profile");
    return raw ? JSON.parse(raw) : null;
  });

  useEffect(() => {
    if (userId) localStorage.setItem("kk_user_id", userId);
  }, [userId]);

  useEffect(() => {
    if (profile) localStorage.setItem("kk_profile", JSON.stringify(profile));
  }, [profile]);

  /** After any sign-in: `res` is the server's {user_id, token}. */
  const signIn = useCallback((res) => {
    setToken(res.token);
    setUserId(res.user_id);
  }, []);

  const clearSession = useCallback(() => {
    setToken(null);
    localStorage.removeItem("kk_user_id");
    localStorage.removeItem("kk_profile");
    setUserId(null);
    setProfile(null);
  }, []);

  function logout() {
    api.logout().catch(() => {});
    clearSession();
  }

  // The server no longer accepts the token (signed out elsewhere, expired).
  useEffect(() => {
    window.addEventListener(AUTH_EXPIRED_EVENT, clearSession);
    return () => window.removeEventListener(AUTH_EXPIRED_EVENT, clearSession);
  }, [clearSession]);

  return (
    <AppContext.Provider value={{ userId, signIn, profile, setProfile, logout }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used within AppProvider");
  return ctx;
}
