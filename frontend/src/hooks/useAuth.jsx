import { createContext, useContext, useEffect, useState } from "react";
import { api, tokenStore } from "../services/api.js";
const Ctx = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!tokenStore.get());
  useEffect(() => {
    if (!tokenStore.get()) return;
    api.me().then(setUser).catch(() => tokenStore.clear()).finally(() => setLoading(false));
  }, []);
  useEffect(() => {
    const f = () => setUser(null);
    window.addEventListener("cm-logout", f);
    return () => window.removeEventListener("cm-logout", f);
  }, []);
  const login = async (u, p) => {
    const r = await api.login(u, p);
    tokenStore.set(r.access_token);
    setUser(r.user);
  };
  const logout = () => { tokenStore.clear(); setUser(null); };
  return <Ctx.Provider value={{ user, loading, login, logout }}>{children}</Ctx.Provider>;
}
export const useAuth = () => useContext(Ctx);
