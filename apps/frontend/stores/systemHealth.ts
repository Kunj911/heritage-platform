import { create } from "zustand";
import { adminService, SystemHealthResponse, SystemHealthMetric } from "@/services/admin";

interface SystemHealthState {
  currentHealth: SystemHealthResponse | null;
  history: SystemHealthMetric[];
  historyCount: number;
  isLoading: boolean;
  error: string | null;

  fetchCurrentHealth: () => Promise<void>;
  fetchHealthHistory: (component?: string, limit?: number) => Promise<void>;
  clearError: () => void;
}

export const useSystemHealthStore = create<SystemHealthState>((set) => ({
  currentHealth: null,
  history: [],
  historyCount: 0,
  isLoading: false,
  error: null,

  fetchCurrentHealth: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getSystemHealth();
      set({ currentHealth: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to load system health checks", isLoading: false });
    }
  },

  fetchHealthHistory: async (component, limit) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getHealthHistory(component, limit);
      set({ history: data.history, historyCount: data.total, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to load system health history", isLoading: false });
    }
  },

  clearError: () => set({ error: null }),
}));
