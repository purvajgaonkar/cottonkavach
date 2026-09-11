import { createContext, useContext, useState, useEffect } from "react";

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [userId, setUserId] = useState(() => localStorage.getItem("kk_user_id"));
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

  function logout() {
    localStorage.removeItem("kk_user_id");
    localStorage.removeItem("kk_profile");
    setUserId(null);
    setProfile(null);
  }

  return (
    <AppContext.Provider value={{ userId, setUserId, profile, setProfile, logout }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used within AppProvider");
  return ctx;
}
