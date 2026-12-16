import { useMutation } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { api } from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import type { User } from "@/types";

interface AuthResponse {
  user: User;
  access: string;
  refresh: string;
}

function useAuthMutation() {
  const setSession = useAuthStore((s) => s.setSession);
  const navigate = useNavigate();
  return useMutation({
    mutationFn: async (vars: { mode: "login" | "register"; email: string; password: string; username?: string }) => {
      if (vars.mode === "register") {
        const { data } = await api.post<AuthResponse>("/auth/register/", {
          email: vars.email,
          username: vars.username?.trim() || vars.email.split("@")[0],
          password: vars.password,
          password2: vars.password,
        });
        return data;
      }
      const { data } = await api.post<AuthResponse>("/auth/token/", {
        email: vars.email,
        password: vars.password,
      });
      return data;
    },
    onSuccess: (data) => {
      setSession(data.user, data.access, data.refresh);
      navigate("/");
    },
  });
}

export function useLogin() {
  const m = useAuthMutation();
  return { ...m, mutate: (email: string, password: string) => m.mutate({ mode: "login", email, password }) };
}

export function useRegister() {
  const m = useAuthMutation();
  return {
    ...m,
    mutate: (email: string, password: string, username?: string) =>
      m.mutate({ mode: "register", email, password, username }),
  };
}
