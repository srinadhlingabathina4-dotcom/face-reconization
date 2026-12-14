import { createContext, useContext, useEffect, useMemo, useState } from "react";

import { authApi, authStorageKeys } from "../services/api";

const AuthContext = createContext(null);

function storedUser() {
  try {
    const user = localStorage.getItem(authStorageKeys.user);
    return user ? JSON.parse(user) : null;
  } catch {
    localStorage.removeItem(authStorageKeys.user);
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() =>
    localStorage.getItem(authStorageKeys.token) ? storedUser() : null,
  );

  const acceptSession = (session) => {
    localStorage.setItem(authStorageKeys.token, session.access_token);
    localStorage.setItem(authStorageKeys.user, JSON.stringify(session.user));
    setUser(session.user);
    return session.user;
  };

  const login = async (credentials) => acceptSession(await authApi.login(credentials));
  const register = async (details) => acceptSession(await authApi.register(details));
  const logout = () => {
    localStorage.removeItem(authStorageKeys.token);
    localStorage.removeItem(authStorageKeys.user);
    setUser(null);
  };

  useEffect(() => {
    const clearSession = () => setUser(null);
    window.addEventListener("agri:unauthorized", clearSession);
    return () => window.removeEventListener("agri:unauthorized", clearSession);
  }, []);

  const value = useMemo(
    () => ({ user, isAuthenticated: Boolean(user), login, register, logout }),
    [user],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside AuthProvider.");
  return value;
}
