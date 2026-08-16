"use client";

import { useCallback, useEffect, useState } from "react";
import { api, setToken } from "@/lib/api";
import type { User } from "@/types/api";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const me = await api.me();
      setUser(me);
    } catch {
      setUser(null);
      setToken(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const login = async (email: string, password: string) => {
    const tokens = await api.login(email, password);
    setToken(tokens.access_token);
    await refresh();
  };

  const register = async (email: string, password: string) => {
    await api.register(email, password);
    await login(email, password);
  };

  const logout = () => {
    setToken(null);
    setUser(null);
  };

  return { user, loading, login, register, logout, refresh };
}
