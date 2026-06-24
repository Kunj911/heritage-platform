import { create } from "zustand";
import {
  adminService,
  UserAnalytics,
  ContentAnalytics,
  ModerationAnalytics,
  SearchAnalytics,
  GISAnalytics,
  AuditAnalytics,
  MetricTrend,
} from "@/services/admin";

interface AnalyticsStore {
  userAnalytics: UserAnalytics | null;
  contentAnalytics: ContentAnalytics | null;
  moderationAnalytics: ModerationAnalytics | null;
  searchAnalytics: SearchAnalytics | null;
  gisAnalytics: GISAnalytics | null;
  auditAnalytics: AuditAnalytics | null;
  trends: Record<string, MetricTrend>;
  isLoading: boolean;
  error: string | null;

  fetchUserAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchContentAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchModerationAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchSearchAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchGISAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchAuditAnalytics: (dateFrom?: string, dateTo?: string) => Promise<void>;
  fetchMetricTrend: (
    metricName: string,
    granularity?: string,
    dateFrom?: string,
    dateTo?: string
  ) => Promise<void>;
  clearError: () => void;
}

export const useAnalyticsStore = create<AnalyticsStore>((set) => ({
  userAnalytics: null,
  contentAnalytics: null,
  moderationAnalytics: null,
  searchAnalytics: null,
  gisAnalytics: null,
  auditAnalytics: null,
  trends: {},
  isLoading: false,
  error: null,

  fetchUserAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getUserAnalytics(dateFrom, dateTo);
      set({ userAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch user analytics", isLoading: false });
    }
  },

  fetchContentAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getContentAnalytics(dateFrom, dateTo);
      set({ contentAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch content analytics", isLoading: false });
    }
  },

  fetchModerationAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getModerationAnalytics(dateFrom, dateTo);
      set({ moderationAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch moderation analytics", isLoading: false });
    }
  },

  fetchSearchAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getSearchAnalytics(dateFrom, dateTo);
      set({ searchAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch search analytics", isLoading: false });
    }
  },

  fetchGISAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getGISAnalytics(dateFrom, dateTo);
      set({ gisAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch GIS analytics", isLoading: false });
    }
  },

  fetchAuditAnalytics: async (dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getAuditAnalytics(dateFrom, dateTo);
      set({ auditAnalytics: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch audit analytics", isLoading: false });
    }
  },

  fetchMetricTrend: async (metricName, granularity = "daily", dateFrom, dateTo) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getMetricTrend(metricName, granularity, dateFrom, dateTo);
      set((state) => ({
        trends: {
          ...state.trends,
          [metricName]: data,
        },
        isLoading: false,
      }));
    } catch (err: any) {
      set({ error: err.message || `Failed to fetch trend for ${metricName}`, isLoading: false });
    }
  },

  clearError: () => set({ error: null }),
}));
