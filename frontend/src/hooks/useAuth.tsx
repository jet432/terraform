import { createContext, useContext, useMemo, useState } from "react";

import { login as loginRequest } from "../services/authService";
import type { Role, User } from "../types";

const STORAGE_KEY = "employee_app_auth";

interface AuthState {
  token: string | null;
  user: User | null;
  role: Role | null;
}

interface AuthContextValue extends AuthState {
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function loadInitialAuthState(): AuthState {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return { token: null, user: null, role: null };
  }

  try {
    const parsed = JSON.parse(raw) as AuthState;
    return parsed;
  } catch {
    return { token: null, user: null, role: null };
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthState>(loadInitialAuthState);

  const value = useMemo<AuthContextValue>(
    () => ({
      ...state,
      isAuthenticated: Boolean(state.token),
      login: async (email: string, password: string) => {
        const response = await loginRequest(email, password);
        const nextState: AuthState = {
          token: response.access_token,
          user: response.user,
          role: response.role,
        };
        setState(nextState);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(nextState));
      },
      logout: () => {
        setState({ token: null, user: null, role: null });
        localStorage.removeItem(STORAGE_KEY);
      },
    }),
    [state]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}
