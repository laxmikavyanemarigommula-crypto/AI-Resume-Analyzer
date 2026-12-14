import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import api from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("skilllens_user");
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem("skilllens_token"));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem("skilllens_token")));

  const clearSession = useCallback(() => {
    localStorage.removeItem("skilllens_token");
    localStorage.removeItem("skilllens_user");
    setToken(null);
    setUser(null);
  }, []);

  const persistSession = useCallback((accessToken, userObj) => {
    localStorage.setItem("skilllens_token", accessToken);
    localStorage.setItem("skilllens_user", JSON.stringify(userObj));
    setToken(accessToken);
    setUser(userObj);
  }, []);

  const refreshUser = useCallback(async () => {
    const activeToken = localStorage.getItem("skilllens_token");
    if (!activeToken) {
      setLoading(false);
      return;
    }
    try {
      const { data } = await api.get("/auth/me");
      localStorage.setItem("skilllens_user", JSON.stringify(data));
      setUser(data);
    } catch {
      clearSession();
    } finally {
      setLoading(false);
    }
  }, [clearSession]);

  useEffect(() => {
    refreshUser();
    const onUnauth = () => clearSession();
    window.addEventListener("skilllens:unauthorized", onUnauth);
    return () => window.removeEventListener("skilllens:unauthorized", onUnauth);
  }, [refreshUser, clearSession]);

  const login = async (email, password) => {
    const { data } = await api.post("/auth/login", { email, password });
    persistSession(data.access_token, data.user);
    return data.user;
  };

  const register = async (payload) => {
    const { data } = await api.post("/auth/register", payload);
    persistSession(data.access_token, data.user);
    return data.user;
  };

  const logout = async () => {
    try {
      if (token) await api.post("/auth/logout");
    } catch {
      // Ignore network errors on stateless logout
    } finally {
      clearSession();
    }
  };

  const updateUserLocal = (updatedUser) => {
    localStorage.setItem("skilllens_user", JSON.stringify(updatedUser));
    setUser(updatedUser);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        login,
        register,
        logout,
        refreshUser,
        updateUserLocal,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
