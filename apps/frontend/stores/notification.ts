// apps/frontend/stores/notification.ts

import { create } from "zustand";
import { notificationService, NotificationItem, NotificationPreferencePayload } from "../services/notification";

interface HeritageNotification extends NotificationItem {
  person_id?: string;
  category?: "birthday" | "anniversary" | "event" | "archive" | "preservation" | "governance" | "contribution" | "reminder";
}

interface NotificationState {
  notifications: HeritageNotification[];
  unreadCount: number;
  isLoading: boolean;
  error: string | null;

  fetchNotifications: (params?: Record<string, any>) => Promise<void>;
  fetchUnreadCount: () => Promise<void>;
  markAsRead: (id: string) => Promise<void>;
  markAllAsRead: () => Promise<void>;
  deleteNotification: (id: string) => Promise<void>;
  addNotification: (title: string, message: string, type?: string, category?: HeritageNotification["category"]) => void;
}

function getCategoryColor(cat?: HeritageNotification["category"]): string {
  switch (cat) {
    case "birthday": return "bg-pink-500";
    case "anniversary": return "bg-rose-500";
    case "event": return "bg-violet-500";
    case "archive": return "bg-slate-500";
    case "preservation": return "bg-emerald-500";
    case "governance": return "bg-amber-500";
    case "contribution": return "bg-sky-500";
    case "reminder": return "bg-orange-500";
    default: return "bg-primary";
  }
}

export const useNotificationStore = create<NotificationState>((set, get) => ({
  notifications: [],
  unreadCount: 0,
  isLoading: false,
  error: null,

  fetchNotifications: async (params) => {
    set({ isLoading: true, error: null });
    try {
      const data = await notificationService.getNotifications(params);
      set({ notifications: data || [], isLoading: false });
    } catch {
      set({ notifications: [], isLoading: false, error: "Could not load notifications" });
    }
  },

  fetchUnreadCount: async () => {
    try {
      const { unread_count } = await notificationService.getUnreadCount();
      set({ unreadCount: unread_count });
    } catch {
      const { notifications } = get();
      set({ unreadCount: notifications.filter(n => n.status === "unread").length });
    }
  },

  markAsRead: async (id) => {
    try { await notificationService.markAsRead(id); } catch {}
    set((state) => {
      const updated = state.notifications.map(n => 
        n.id === id ? { ...n, status: "read" as const, read_at: new Date().toISOString() } : n
      );
      return { notifications: updated, unreadCount: Math.max(0, state.unreadCount - 1) };
    });
  },

  markAllAsRead: async () => {
    try { await notificationService.markAllAsRead(); } catch {}
    set((state) => ({
      notifications: state.notifications.map(n => ({ ...n, status: "read" as const, read_at: new Date().toISOString() })),
      unreadCount: 0,
    }));
  },

  deleteNotification: async (id) => {
    try { await notificationService.deleteNotification(id); } catch {}
    set((state) => {
      const isUnread = state.notifications.find(n => n.id === id)?.status === "unread";
      return {
        notifications: state.notifications.filter(n => n.id !== id),
        unreadCount: isUnread ? Math.max(0, state.unreadCount - 1) : state.unreadCount,
      };
    });
  },

  addNotification: (title, message, type = "system_alert", category = "contribution") => {
    const mockItem: HeritageNotification = {
      id: Math.random().toString(36).substring(2, 9),
      user_id: "current",
      title,
      message,
      notification_type: type,
      priority: "normal",
      status: "unread",
      created_at: new Date().toISOString(),
      category,
    };
    set((state) => ({
      notifications: [mockItem, ...state.notifications],
      unreadCount: state.unreadCount + 1,
    }));
  },
}));

interface NotificationPreferenceState {
  preferences: NotificationPreferencePayload | null;
  isLoading: boolean;
  error: string | null;
  fetchPreferences: () => Promise<void>;
  updatePreferences: (payload: NotificationPreferencePayload) => Promise<void>;
}

const usePreferenceStore = create<NotificationPreferenceState>((set) => ({
  preferences: null,
  isLoading: false,
  error: null,

  fetchPreferences: async () => {
    set({ isLoading: true, error: null });
    try {
      const preferences = await notificationService.getPreferences();
      set({ preferences, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to fetch preferences", isLoading: false });
    }
  },

  updatePreferences: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      const preferences = await notificationService.updatePreferences(payload);
      set({ preferences, isLoading: false });
    } catch (err: any) {
      set({ error: err.message || "Failed to update preferences", isLoading: false });
    }
  },
}));

export { getCategoryColor, usePreferenceStore };
export type { HeritageNotification };
