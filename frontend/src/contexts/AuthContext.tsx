/**
 * AuthContext — global authentication state provider.
 *
 * Persists tokens to localStorage and provides login/logout/user state
 * accessible throughout the app via useAuth() hook.
 */

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from 'react';
import toast from 'react-hot-toast';
import * as authApi from '@/api/auth';
import { clearAuthStorage, STORAGE_KEYS } from '@/api/client';
import type { LoginRequest, RegisterRequest, User } from '@/types/auth';

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  isAdmin: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // On mount: try to restore session from localStorage
  useEffect(() => {
    const restoreSession = async () => {
      const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
      const savedUser = localStorage.getItem(STORAGE_KEYS.USER);

      if (!token) {
        setIsLoading(false);
        return;
      }

      // Restore user from localStorage immediately to prevent flicker
      if (savedUser) {
        try {
          setUser(JSON.parse(savedUser));
        } catch {
          // ignore parse error
        }
      }

      try {
        // Verify token is still valid with server
        const currentUser = await authApi.getCurrentUser();
        setUser(currentUser);
        localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(currentUser));
      } catch {
        // Access token expired — try refresh token
        const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
        if (refreshToken) {
          try {
            const tokens = await authApi.refreshToken(refreshToken);
            localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, tokens.access_token);
            localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, tokens.refresh_token);
            const currentUser = await authApi.getCurrentUser();
            setUser(currentUser);
            localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(currentUser));
          } catch {
            // Refresh token also expired — force logout
            clearAuthStorage();
            setUser(null);
          }
        } else {
          clearAuthStorage();
          setUser(null);
        }
      } finally {
        setIsLoading(false);
      }
    };
    restoreSession();
  }, []);

  const login = useCallback(async (credentials: LoginRequest) => {
    const tokens = await authApi.login(credentials);
    localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, tokens.access_token);
    localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, tokens.refresh_token);
    const currentUser = await authApi.getCurrentUser();
    setUser(currentUser);
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(currentUser));
    toast.success(`Welcome back, ${currentUser.username}!`);
  }, []);

  const register = useCallback(async (data: RegisterRequest) => {
    await authApi.register(data);
    toast.success('Account created! Please log in.');
  }, []);

  const logout = useCallback(async () => {
    const refreshToken = localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
    try {
      if (refreshToken) {
        await authApi.logout(refreshToken);
      }
    } catch {
      // Ignore logout errors
    } finally {
      clearAuthStorage();
      setUser(null);
      toast.success('Logged out successfully');
    }
  }, []);

  const value: AuthContextValue = {
    user,
    isAuthenticated: !!user,
    isLoading,
    isAdmin: user?.role === 'admin',
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}