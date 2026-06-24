// apps/frontend/stores/audit.ts

import { create } from "zustand";
import { moderationService } from "../services/moderation";

interface AuditState {
  logs: any[];
  isLoading: boolean;
  error: string | null;

  fetchAuditLogs: (params?: Record<string, any>) => Promise<void>;
}

export const useAuditStore = create<AuditState>((set) => ({
  logs: [],
  isLoading: false,
  error: null,

  fetchAuditLogs: async (params) => {
    set({ isLoading: true, error: null });
    try {
      const data = await moderationService.getAuditLogs(params);
      set({ logs: data || [], isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Failed to load audit logs", isLoading: false });
    }
  }
}));
