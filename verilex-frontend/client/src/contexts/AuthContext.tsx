import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { authApi, type AuthUser } from "@/lib/endpoints";
import { tokenStorage } from "@/lib/api";

interface AuthContextValue {
  user: AuthUser | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (payload: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    company?: string;
  }) => Promise<void>;
  logout: () => void;
  updateUser: (updated: AuthUser) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const USER_STORAGE_KEY = "verilex_user";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Rehydrate the session from localStorage on first load.
    const token = tokenStorage.getAccessToken();
    const storedUser = localStorage.getItem(USER_STORAGE_KEY);
    if (token && storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch {
        localStorage.removeItem(USER_STORAGE_KEY);
      }
    }
    setIsLoading(false);
  }, []);

  const persistSession = (data: { access_token: string; refresh_token: string; user: AuthUser }) => {
    tokenStorage.setTokens(data.access_token, data.refresh_token);
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(data.user));
    setUser(data.user);
  };

  const login = async (email: string, password: string) => {
    const data = await authApi.login({ email, password });
    persistSession(data);
  };

  const signup = async (payload: {
    email: string;
    username: string;
    password: string;
    full_name?: string;
    company?: string;
  }) => {
    const data = await authApi.signup(payload);
    persistSession(data);
  };

  const logout = () => {
    tokenStorage.clearTokens();
    localStorage.removeItem(USER_STORAGE_KEY);
    setUser(null);
    window.location.href = "/signin";
  };

  const updateUser = (updated: AuthUser) => {
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(updated));
    setUser(updated);
  };

  return (
    <AuthContext.Provider
      value={{ user, isLoading, isAuthenticated: !!user, login, signup, logout, updateUser }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
