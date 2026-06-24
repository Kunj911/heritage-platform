import { create } from "zustand";
import {
  adminService,
  DashboardSummary,
  AnalyticsReport,
  ReportExport,
  AdminUser,
} from "@/services/admin";

interface AdminState {
  dashboardSummary: DashboardSummary | null;
  reports: AnalyticsReport[];
  reportsCount: number;
  exports: Record<string, ReportExport>;
  users: AdminUser[];
  usersCount: number;
  isLoading: boolean;
  error: string | null;

  fetchDashboardSummary: () => Promise<void>;
  fetchReports: (limit?: number, offset?: number) => Promise<void>;
  createReport: (payload: {
    name: string;
    description?: string;
    report_type: string;
    date_range_preset?: string;
    date_from?: string;
    date_to?: string;
    filters?: Record<string, unknown>;
    is_public?: boolean;
  }) => Promise<AnalyticsReport | null>;
  triggerReportExport: (payload: {
    report_type: string;
    format: "csv" | "xlsx" | "pdf";
    date_range_preset?: string;
    date_from?: string;
    date_to?: string;
    filters?: Record<string, unknown>;
  }) => Promise<ReportExport | null>;
  fetchUsers: (limit?: number, offset?: number, search?: string) => Promise<void>;
  clearError: () => void;
}

export const useAdminStore = create<AdminState>((set) => ({
  dashboardSummary: null,
  reports: [],
  reportsCount: 0,
  exports: {},
  users: [],
  usersCount: 0,
  isLoading: false,
  error: null,

  fetchDashboardSummary: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.getDashboardSummary();
      set({ dashboardSummary: data, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to load dashboard summary", isLoading: false });
    }
  },

  fetchReports: async (limit, offset) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.listReports(limit, offset);
      set({ reports: data.reports, reportsCount: data.total, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to load saved reports", isLoading: false });
    }
  },

  createReport: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      const report = await adminService.createReport(payload);
      set((state) => ({
        reports: [report, ...state.reports],
        reportsCount: state.reportsCount + 1,
        isLoading: false,
      }));
      return report;
    } catch (err: any) {
      set({ error: err.message || "Failed to create saved report", isLoading: false });
      return null;
    }
  },

  triggerReportExport: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      const exp = await adminService.triggerExport(payload);
      set((state) => ({
        exports: {
          ...state.exports,
          [exp.id]: exp,
        },
        isLoading: false,
      }));
      return exp;
    } catch (err: any) {
      set({ error: err.message || "Failed to export report", isLoading: false });
      return null;
    }
  },

  fetchUsers: async (limit, offset, search) => {
    set({ isLoading: true, error: null });
    try {
      const data = await adminService.listUsers(limit, offset, search);
      set({ users: data.users, usersCount: data.total, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to list platform users", isLoading: false });
    }
  },

  clearError: () => set({ error: null }),
}));
