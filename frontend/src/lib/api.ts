import axios from "axios";
import { useAuthStore } from "@/stores/auth-store";

export const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Refresh once on 401, then retry the original request.
let refreshing: Promise<string | null> | null = null;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const status = error.response?.status;
    if (status !== 401 || original._retried || original.url?.includes("/auth/token")) {
      return Promise.reject(error);
    }
    const store = useAuthStore.getState();
    if (!store.refreshToken) {
      store.logout();
      return Promise.reject(error);
    }
    refreshing ??= axios
      .post<{ access: string }>("/api/auth/token/refresh/", {
        refresh: store.refreshToken,
      })
      .then((res) => {
        store.setTokens(res.data.access, store.refreshToken!);
        return res.data.access;
      })
      .catch(() => {
        store.logout();
        return null;
      })
      .finally(() => {
        refreshing = null;
      });

    const token = await refreshing;
    if (!token) return Promise.reject(error);
    original._retried = true;
    original.headers.Authorization = `Bearer ${token}`;
    return api(original);
  }
);
