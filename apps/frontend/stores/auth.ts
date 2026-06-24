import { create } from "zustand";
import { User } from "../types";
import { authService } from "../services/auth";

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  sessionExpiredCode: string | null;
  initialized: boolean;
  login: (payload: any) => Promise<void>;
  register: (payload: any) => Promise<void>;
  loadProfile: () => Promise<void>;
  logout: () => Promise<void>;
  clearError: () => void;
  clearSessionExpired: () => void;
  hasPermission: (perm: string) => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,
  sessionExpiredCode: null,
  initialized: false,

  login: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      await authService.login(payload);
      set({ isAuthenticated: true, isLoading: false });
      await get().loadProfile();
    } catch (err: any) {
      set({
        error: err?.message || "Failed to log in",
        isLoading: false,
        isAuthenticated: false,
      });
      throw err;
    }
  },

  register: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      await authService.register(payload);
      set({ isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Registration failed", isLoading: false });
      throw err;
    }
  },

  loadProfile: async () => {
    try {
      const user = await authService.getProfile();
      set({ user, isAuthenticated: true, isLoading: false, initialized: true });
    } catch {
      set({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        initialized: true,
      });
    }
  },

  logout: async () => {
    set({ isLoading: true });
    try {
      await authService.logout();
    } catch (_) {}
    set({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
      sessionExpiredCode: null,
    });
  },

  clearError: () => set({ error: null }),

  clearSessionExpired: () => set({ sessionExpiredCode: null }),

  hasPermission: (perm: string) => {
    const { user } = get();
    if (!user || !user.permissions) return false;
    return user.permissions.some((p) => {
      if (p === "*" || p === "admin.access") return true;
      if (p.endsWith(".*")) {
        const prefix = p.slice(0, -2);
        return perm.startsWith(prefix);
      }
      return p === perm;
    });
  },
}));

// Listen for session expired events from api-client
if (typeof window !== "undefined") {
  window.addEventListener("auth:session_expired", ((e: CustomEvent) => {
    const { code } = e.detail;
    useAuthStore.getState().logout();
    useAuthStore.setState({ sessionExpiredCode: code || "SESSION_EXPIRED" });
  }) as EventListener);
}
