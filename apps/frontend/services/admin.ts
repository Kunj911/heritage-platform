/**
 * Admin Service — Frontend API layer for all Admin & Analytics endpoints
 */

import { API_BASE_URL } from "@/lib/config";

export interface DashboardSummary {
  total_users: number;
  active_users_today: number;
  total_heritage_assets: number;
  published_assets: number;
  pending_reviews: number;
  pending_verifications: number;
  total_media_assets: number;
  search_queries_today: number;
  map_views_today: number;
  notification_delivery_rate: number;
  system_health: "healthy" | "degraded" | "unhealthy";
  generated_at: string;
}

export interface UserAnalytics {
  total_users: number;
  new_users_today: number;
  new_users_week: number;
  new_users_month: number;
  daily_active_users: number;
  monthly_active_users: number;
  role_distribution: Record<string, number>;
  top_regions: Array<Record<string, unknown>>;
}

export interface ContentAnalytics {
  total_assets: number;
  published_assets: number;
  draft_assets: number;
  assets_created_today: number;
  assets_created_week: number;
  contributions_submitted: number;
  contributions_approved: number;
  contributions_rejected: number;
  contributions_pending: number;
  media_uploaded: number;
  media_approved: number;
  content_by_type: Record<string, number>;
}

export interface ModerationAnalytics {
  pending_reviews: number;
  pending_verifications: number;
  approved_today: number;
  rejected_today: number;
  avg_review_time_hours: number;
  approval_rate_percent: number;
  rejection_rate_percent: number;
  reviews_by_moderator: Array<Record<string, unknown>>;
  publication_throughput_week: number;
}

export interface SearchAnalytics {
  total_searches_today: number;
  total_searches_week: number;
  popular_queries: Array<{ query: string; count: number }>;
  no_result_queries: Array<{ query: string; count: number }>;
  avg_results_per_query: number;
  autocomplete_usage_percent: number;
  filter_usage_percent: number;
}

export interface GISAnalytics {
  map_views_today: number;
  map_views_week: number;
  nearby_searches: number;
  radius_searches: number;
  top_regions: Array<Record<string, unknown>>;
  protected_zone_views: number;
  layer_usage: Record<string, number>;
}

export interface AuditAnalytics {
  user_actions_today: number;
  admin_actions_today: number;
  permission_changes_week: number;
  publication_actions_week: number;
  security_events_week: number;
  recent_events: Array<{
    id: string;
    event_type: string;
    user_id: string | null;
    created_at: string;
  }>;
}

export interface MetricPoint {
  timestamp: string;
  value: number;
  dimension_value: string | null;
}

export interface MetricTrend {
  metric_name: string;
  granularity: string;
  points: MetricPoint[];
  total: number;
}

export interface AnalyticsReport {
  id: string;
  name: string;
  description: string | null;
  report_type: string;
  date_range_preset: string | null;
  date_from: string | null;
  date_to: string | null;
  filters: Record<string, unknown>;
  last_generated_at: string | null;
  is_public: boolean;
  is_scheduled: boolean;
  created_at: string;
}

export interface ReportExport {
  id: string;
  report_id: string | null;
  format: "csv" | "xlsx" | "pdf";
  status: "queued" | "processing" | "completed" | "failed";
  file_url: string | null;
  file_size_bytes: number | null;
  row_count: number | null;
  error_message: string | null;
  created_at: string;
  completed_at: string | null;
  expires_at: string | null;
}

export interface ComponentHealth {
  component: string;
  status: "healthy" | "degraded" | "unhealthy" | "unknown";
  response_time_ms: number | null;
  details: Record<string, unknown>;
  error_message: string | null;
  checked_at: string;
}

export interface SystemHealthResponse {
  overall_status: "healthy" | "degraded" | "unhealthy";
  components: ComponentHealth[];
  checked_at: string;
}

export interface SystemHealthMetric {
  id: string;
  component: string;
  status: string;
  response_time_ms: number | null;
  details: Record<string, unknown>;
  error_message: string | null;
  checked_at: string;
}

export interface AdminUser {
  id: string;
  email: string;
  display_name: string;
  status: string;
  roles: string[];
  created_at: string | null;
}

async function authFetch(url: string, options?: RequestInit): Promise<Response> {
  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;
  return fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options?.headers || {}),
    },
  });
}

export const adminService = {
  // Executive Dashboard Summary
  getDashboardSummary: async (): Promise<DashboardSummary> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/dashboard`);
    if (!res.ok) throw new Error("Failed to load dashboard summary");
    return res.json();
  },

  // Analytics
  getUserAnalytics: async (dateFrom?: string, dateTo?: string): Promise<UserAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/users?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load user analytics");
    return res.json();
  },

  getContentAnalytics: async (dateFrom?: string, dateTo?: string): Promise<ContentAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/content?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load content analytics");
    return res.json();
  },

  getModerationAnalytics: async (dateFrom?: string, dateTo?: string): Promise<ModerationAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/moderation?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load moderation analytics");
    return res.json();
  },

  getSearchAnalytics: async (dateFrom?: string, dateTo?: string): Promise<SearchAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/search?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load search analytics");
    return res.json();
  },

  getGISAnalytics: async (dateFrom?: string, dateTo?: string): Promise<GISAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/maps?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load GIS analytics");
    return res.json();
  },

  getAuditAnalytics: async (dateFrom?: string, dateTo?: string): Promise<AuditAnalytics> => {
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/audit?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load audit analytics");
    return res.json();
  },

  getMetricTrend: async (
    metricName: string,
    granularity = "daily",
    dateFrom?: string,
    dateTo?: string
  ): Promise<MetricTrend> => {
    const params = new URLSearchParams({ metric_name: metricName, granularity });
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/analytics/trends?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load metric trend");
    return res.json();
  },

  // Saved Reports
  listReports: async (limit = 50, offset = 0): Promise<{ reports: AnalyticsReport[]; total: number }> => {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/reports?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to list reports");
    return res.json();
  },

  createReport: async (payload: {
    name: string;
    description?: string;
    report_type: string;
    date_range_preset?: string;
    date_from?: string;
    date_to?: string;
    filters?: Record<string, unknown>;
    is_public?: boolean;
  }): Promise<AnalyticsReport> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/reports`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Failed to create saved report");
    return res.json();
  },

  // Report Export
  triggerExport: async (payload: {
    report_type: string;
    format: "csv" | "xlsx" | "pdf";
    date_range_preset?: string;
    date_from?: string;
    date_to?: string;
    filters?: Record<string, unknown>;
  }): Promise<ReportExport> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/reports/export`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Failed to trigger report export");
    return res.json();
  },

  getDownloadUrl: (exportId: string): string => {
    const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : "";
    return `${API_BASE_URL}/api/v1/admin/reports/exports/${exportId}/download?token=${token}`;
  },

  // System Health
  getSystemHealth: async (): Promise<SystemHealthResponse> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/system-health`);
    if (!res.ok) throw new Error("Failed to run system health check");
    return res.json();
  },

  getHealthHistory: async (
    component?: string,
    limit = 50
  ): Promise<{ history: SystemHealthMetric[]; total: number }> => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (component) params.set("component", component);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/system-health/history?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to load system health history");
    return res.json();
  },

  // User Management
  listUsers: async (
    limit = 50,
    offset = 0,
    search?: string
  ): Promise<{ users: AdminUser[]; total: number }> => {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset) });
    if (search) params.set("search", search);
    const res = await authFetch(`${API_BASE_URL}/api/v1/admin/users?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to list users");
    return res.json();
  },

  // Media Management
  deleteMediaAsset: async (id: string, permanent = false, reason = ""): Promise<void> => {
    const params = new URLSearchParams();
    if (permanent) params.set("permanent", "true");
    if (reason) params.set("reason", reason);
    const url = `${API_BASE_URL}/api/v1/media/${id}?${params.toString()}`;
    const res = await authFetch(url, { method: "DELETE" });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data?.error?.message || data?.detail || "Failed to delete media asset");
    }
  },

  adminDeleteMediaAsset: async (id: string, reason = ""): Promise<void> => {
    const params = new URLSearchParams();
    if (reason) params.set("reason", reason);
    const url = `${API_BASE_URL}/api/v1/admin/media/${id}?${params.toString()}`;
    const res = await authFetch(url, { method: "DELETE" });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data?.error?.message || data?.detail || "Failed to delete media asset");
    }
  },
};
