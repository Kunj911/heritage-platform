// apps/frontend/stores/notification.test.ts

import { expect, test, vi, beforeEach } from "vitest";
import { useNotificationStore, usePreferenceStore } from "./notification";

// Mock notificationService
vi.mock("../services/notification", () => ({
  notificationService: {
    getNotifications: vi.fn().mockResolvedValue([
      { id: "n1", title: "Taj Mahal Approved", message: "Approved text", priority: "normal", status: "unread", created_at: new Date().toISOString() }
    ]),
    getUnreadCount: vi.fn().mockResolvedValue({ unread_count: 1 }),
    markAsRead: vi.fn().mockResolvedValue({ id: "n1", status: "read" }),
    markAllAsRead: vi.fn().mockResolvedValue({ status: "success", message: "success" }),
    deleteNotification: vi.fn().mockResolvedValue(undefined),
    getPreferences: vi.fn().mockResolvedValue({ email_enabled: true, in_app_enabled: true }),
    updatePreferences: vi.fn().mockResolvedValue({ email_enabled: false, in_app_enabled: true })
  }
}));

import { notificationService } from "../services/notification";

beforeEach(() => {
  vi.clearAllMocks();
  useNotificationStore.setState({
    notifications: [],
    unreadCount: 0,
    isLoading: false,
    error: null
  });
  usePreferenceStore.setState({
    preferences: null,
    isLoading: false,
    error: null
  });
});

test("initial notification store state", () => {
  const state = useNotificationStore.getState();
  expect(state.notifications).toEqual([]);
  expect(state.unreadCount).toBe(0);
});

test("fetchNotifications loads notifications list", async () => {
  const store = useNotificationStore.getState();
  await store.fetchNotifications();

  const state = useNotificationStore.getState();
  expect(state.notifications).toHaveLength(1);
  expect(state.notifications[0].title).toBe("Taj Mahal Approved");
  expect(notificationService.getNotifications).toHaveBeenCalledOnce();
});

test("markAsRead updates unread count and local status", async () => {
  useNotificationStore.setState({
    notifications: [{ id: "n1", user_id: "u1", title: "Title", message: "Message", notification_type: "type", priority: "normal", status: "unread", created_at: new Date().toISOString() }],
    unreadCount: 1
  });

  const store = useNotificationStore.getState();
  await store.markAsRead("n1");

  const state = useNotificationStore.getState();
  expect(state.notifications[0].status).toBe("read");
  expect(state.unreadCount).toBe(0);
  expect(notificationService.markAsRead).toHaveBeenCalledWith("n1");
});

test("deleteNotification removes notification from state", async () => {
  useNotificationStore.setState({
    notifications: [{ id: "n1", user_id: "u1", title: "Title", message: "Message", notification_type: "type", priority: "normal", status: "unread", created_at: new Date().toISOString() }],
    unreadCount: 1
  });

  const store = useNotificationStore.getState();
  await store.deleteNotification("n1");

  const state = useNotificationStore.getState();
  expect(state.notifications).toHaveLength(0);
  expect(state.unreadCount).toBe(0);
  expect(notificationService.deleteNotification).toHaveBeenCalledWith("n1");
});

test("updatePreferences updates store preferences", async () => {
  const store = usePreferenceStore.getState();
  await store.updatePreferences({ email_enabled: false });

  const state = usePreferenceStore.getState();
  expect(state.preferences.email_enabled).toBe(false);
  expect(notificationService.updatePreferences).toHaveBeenCalledWith({ email_enabled: false });
});
