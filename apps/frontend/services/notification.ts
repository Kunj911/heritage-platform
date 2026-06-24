// apps/frontend/services/notification.ts

import { apiClient } from "../lib/api-client";

export interface NotificationItem {
  id: string;
  user_id: string;
  title: string;
  message: string;
  notification_type: string;
  priority: "low" | "normal" | "high" | "critical";
  status: "unread" | "read" | "archived";
  action_url?: string;
  read_at?: string;
  created_at: string;
}

export interface NotificationPreferencePayload {
  email_enabled?: boolean;
  in_app_enabled?: boolean;
  digest_frequency?: string;
  quiet_hours_start?: string;
  quiet_hours_end?: string;
  categories_disabled?: string[];
}

export const notificationService = {
  getNotifications: async (params?: Record<string, any>): Promise<NotificationItem[]> => {
    return apiClient.get<NotificationItem[]>("/notifications", { params });
  },

  getUnreadCount: async (): Promise<{ unread_count: number }> => {
    return apiClient.get<{ unread_count: number }>("/notifications/unread-count");
  },

  markAsRead: async (id: string): Promise<NotificationItem> => {
    return apiClient.patch<NotificationItem>(`/notifications/${id}/read`);
  },

  markAllAsRead: async (): Promise<{ status: string; message: string }> => {
    return apiClient.patch<{ status: string; message: string }>("/notifications/read-all");
  },

  deleteNotification: async (id: string): Promise<void> => {
    return apiClient.delete<void>(`/notifications/${id}`);
  },

  getPreferences: async (): Promise<any> => {
    return apiClient.get<any>("/notifications/preferences");
  },

  updatePreferences: async (payload: NotificationPreferencePayload): Promise<any> => {
    return apiClient.patch<any>("/notifications/preferences", payload);
  }
};
