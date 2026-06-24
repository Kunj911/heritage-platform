// apps/frontend/app/notifications/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useNotificationStore, usePreferenceStore } from "../../stores/notification";
import { useAuthStore } from "../../stores/auth";
import { Button } from "../../components/ui/Button";
import { Badge } from "../../components/ui/Badge";
import { useUIStore } from "../../stores/ui";
import { useRouter } from "next/navigation";

export default function NotificationCenterPage() {
  const router = useRouter();
  const addToast = useUIStore(state => state.addToast);
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { notifications, fetchNotifications, markAsRead, markAllAsRead, deleteNotification, unreadCount, isLoading: notifLoading } = useNotificationStore();
  const { preferences, fetchPreferences, updatePreferences, isLoading: prefLoading } = usePreferenceStore();

  const [activeTab, setActiveTab] = useState<"inbox" | "settings">("inbox");
  const [statusFilter, setStatusFilter] = useState("all");
  const [priorityFilter, setPriorityFilter] = useState("all");

  // Local preferences form state
  const [emailEnabled, setEmailEnabled] = useState(true);
  const [inAppEnabled, setInAppEnabled] = useState(true);
  const [digestFrequency, setDigestFrequency] = useState("instant");
  const [quietStart, setQuietStart] = useState("");
  const [quietEnd, setQuietEnd] = useState("");
  const [disabledCategories, setDisabledCategories] = useState<string[]>([]);

  useEffect(() => {
    if (!isAuthenticated && !authLoading) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchNotifications();
      fetchPreferences();
    }
  }, [isAuthenticated, fetchNotifications, fetchPreferences]);

  // Sync state when preferences are loaded
  useEffect(() => {
    if (preferences) {
      setEmailEnabled(preferences.email_enabled ?? true);
      setInAppEnabled(preferences.in_app_enabled ?? true);
      setDigestFrequency(preferences.digest_frequency ?? "instant");
      setQuietStart(preferences.quiet_hours_start || "");
      setQuietEnd(preferences.quiet_hours_end || "");
      setDisabledCategories(preferences.categories_disabled || []);
    }
  }, [preferences]);

  if (authLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-6 bg-cream dark:bg-charcoal">
        <div className="animate-pulse space-y-4 max-w-md w-full">
          <div className="h-6 w-24 bg-charcoal/10 rounded" />
          <div className="h-20 w-full bg-charcoal/10 rounded" />
        </div>
      </div>
    );
  }

  // Filter list
  const filteredNotifications = notifications.filter(n => {
    const matchesStatus = statusFilter === "all" ? true : n.status === statusFilter;
    const matchesPriority = priorityFilter === "all" ? true : n.priority === priorityFilter;
    return matchesStatus && matchesPriority;
  });

  const handleSavePreferences = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      // Basic client-side validation
      const timeRegex = /^(?:[01]\d|2[0-3]):[0-5]\d$/;
      if (quietStart && !timeRegex.test(quietStart)) {
        addToast("error", "Quiet hours start must be in HH:MM format (24-hour UTC)");
        return;
      }
      if (quietEnd && !timeRegex.test(quietEnd)) {
        addToast("error", "Quiet hours end must be in HH:MM format (24-hour UTC)");
        return;
      }

      await updatePreferences({
        email_enabled: emailEnabled,
        in_app_enabled: inAppEnabled,
        digest_frequency: digestFrequency,
        quiet_hours_start: quietStart || undefined,
        quiet_hours_end: quietEnd || undefined,
        categories_disabled: disabledCategories
      });
      addToast("success", "Notification preferences saved successfully!");
    } catch (_) {
      addToast("error", "Failed to save preferences.");
    }
  };

  const handleToggleCategory = (category: string) => {
    setDisabledCategories(prev =>
      prev.includes(category) ? prev.filter(c => c !== category) : [...prev, category]
    );
  };

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            Notification Center
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            View system alerts, registry updates, verification notifications, and manage channels.
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-charcoal/10 dark:border-cream/10">
        <button
          onClick={() => setActiveTab("inbox")}
          className={`px-4 py-2 text-sm font-semibold border-b-2 transition-all focus:outline-none ${
            activeTab === "inbox"
              ? "border-primary text-primary dark:text-cream font-bold"
              : "border-transparent text-charcoal/50 dark:text-cream/50"
          }`}
        >
          Inbox ({unreadCount} Unread)
        </button>
        <button
          onClick={() => setActiveTab("settings")}
          className={`px-4 py-2 text-sm font-semibold border-b-2 transition-all focus:outline-none ${
            activeTab === "settings"
              ? "border-primary text-primary dark:text-cream font-bold"
              : "border-transparent text-charcoal/50 dark:text-cream/50"
          }`}
        >
          Preferences Settings
        </button>
      </div>

      {/* Inbox Tab content */}
      {activeTab === "inbox" && (
        <div className="space-y-6">
          {/* Filters and Actions */}
          <div className="flex flex-wrap items-center justify-between gap-4 p-4 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream/50 dark:bg-charcoal/50">
            <div className="flex flex-wrap gap-3">
              <select
                value={statusFilter}
                onChange={e => setStatusFilter(e.target.value)}
                className="px-3 py-1.5 text-xs border rounded bg-cream dark:bg-charcoal border-charcoal/20 text-charcoal dark:text-cream"
              >
                <option value="all">All Statuses</option>
                <option value="unread">Unread</option>
                <option value="read">Read</option>
              </select>

              <select
                value={priorityFilter}
                onChange={e => setPriorityFilter(e.target.value)}
                className="px-3 py-1.5 text-xs border rounded bg-cream dark:bg-charcoal border-charcoal/20 text-charcoal dark:text-cream"
              >
                <option value="all">All Priorities</option>
                <option value="low">Low</option>
                <option value="normal">Normal</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>

            {unreadCount > 0 && (
              <Button size="sm" variant="outline" onClick={() => markAllAsRead()}>
                Mark All as Read
              </Button>
            )}
          </div>

          {/* List display */}
          {notifLoading ? (
            <div className="text-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto"></div>
            </div>
          ) : filteredNotifications.length > 0 ? (
            <div className="space-y-3">
              {filteredNotifications.map((item) => (
                <div
                  key={item.id}
                  className={`p-5 rounded-lg border transition-all flex justify-between items-start gap-4 ${
                    item.status === "unread"
                      ? "bg-primary/5 border-primary/20"
                      : "bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10"
                  }`}
                >
                  <div className="space-y-1.5 flex-1 min-w-0">
                    <div className="flex items-center gap-2.5 flex-wrap">
                      <span className="font-bold text-sm text-charcoal dark:text-cream block">
                        {item.title}
                      </span>
                      <Badge variant={item.priority === "critical" || item.priority === "high" ? "alert" : "neutral"}>
                        {item.priority}
                      </Badge>
                      {item.status === "unread" && (
                        <span className="h-1.5 w-1.5 rounded-full bg-secondary" />
                      )}
                    </div>
                    <p className="text-xs sm:text-sm text-charcoal/70 dark:text-cream/70 leading-relaxed">
                      {item.message}
                    </p>
                    <span className="text-[10px] font-mono text-charcoal/40 dark:text-cream/40 block mt-1">
                      {new Date(item.created_at).toLocaleString()}
                    </span>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    {item.status === "unread" && (
                      <Button size="sm" variant="outline" className="text-xs" onClick={() => markAsRead(item.id)}>
                        Read
                      </Button>
                    )}
                    <Button size="sm" variant="outline" className="text-xs text-alert border-alert/20 hover:bg-alert/5" onClick={() => deleteNotification(item.id)}>
                      Delete
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-20 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
              <span className="text-4xl block mb-2">📬</span>
              <h4 className="text-sm font-bold text-charcoal/60 dark:text-cream/60">No notifications found</h4>
            </div>
          )}
        </div>
      )}

      {/* Preferences Tab content */}
      {activeTab === "settings" && preferences && (
        <form onSubmit={handleSavePreferences} className="max-w-2xl p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
          <h2 className="text-lg font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">Delivery Channels</h2>

          {/* Toggle Switches */}
          <div className="space-y-4">
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={emailEnabled}
                onChange={e => setEmailEnabled(e.target.checked)}
                className="h-4 w-4 rounded border-charcoal/20 text-primary focus:ring-secondary/50"
              />
              <div>
                <span className="text-sm font-bold block">Enable Email Notifications</span>
                <span className="text-xs text-charcoal/50 dark:text-cream/50">Receive alerts directly to your registered email account</span>
              </div>
            </label>

            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={inAppEnabled}
                onChange={e => setInAppEnabled(e.target.checked)}
                className="h-4 w-4 rounded border-charcoal/20 text-primary"
              />
              <div>
                <span className="text-sm font-bold block">Enable In-App Notifications</span>
                <span className="text-xs text-charcoal/50 dark:text-cream/50">Show unread count badges in header navigation bell</span>
              </div>
            </label>
          </div>

          {/* Digest selection */}
          <div className="space-y-2 pt-2">
            <label className="text-xs font-bold uppercase tracking-wide block">Digest Frequency</label>
            <select
              value={digestFrequency}
              onChange={e => setDigestFrequency(e.target.value)}
              className="px-3 py-2 text-sm border rounded bg-cream dark:bg-charcoal border-charcoal/20 text-charcoal dark:text-cream w-full max-w-xs focus:outline-none"
            >
              <option value="instant">Instant Real-time Alerts</option>
              <option value="daily">Daily Summary Digest</option>
              <option value="weekly">Weekly Summary Digest</option>
            </select>
          </div>

          {/* Quiet Hours */}
          <div className="space-y-3 pt-2">
            <h3 className="text-xs font-bold uppercase tracking-wide block">Quiet Hours (24-Hour UTC style, e.g. 22:00)</h3>
            <div className="grid grid-cols-2 gap-4 max-w-xs">
              <div>
                <label className="text-[10px] text-charcoal/60 dark:text-cream/60 block mb-1">Start Time</label>
                <input
                  type="text"
                  placeholder="22:00"
                  value={quietStart}
                  onChange={e => setQuietStart(e.target.value)}
                  className="w-full px-3 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 text-charcoal dark:text-cream"
                />
              </div>
              <div>
                <label className="text-[10px] text-charcoal/60 dark:text-cream/60 block mb-1">End Time</label>
                <input
                  type="text"
                  placeholder="08:00"
                  value={quietEnd}
                  onChange={e => setQuietEnd(e.target.value)}
                  className="w-full px-3 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 text-charcoal dark:text-cream"
                />
              </div>
            </div>
          </div>

          {/* Disabled Categories Checklist */}
          <div className="space-y-3 pt-2">
            <h3 className="text-xs font-bold uppercase tracking-wide block">Excluded Notification Types</h3>
            <div className="space-y-2.5">
              {[
                { key: "contribution_submitted", label: "Contribution Submitted Updates" },
                { key: "contribution_approved", label: "Contribution Approved Notifications" },
                { key: "contribution_rejected", label: "Contribution Rejected Alerts" },
                { key: "review_assigned", label: "Review Assignment Tasks" },
                { key: "verification_requested", label: "Verification Evidence Requests" },
                { key: "security_alert", label: "Security & Login Alerts" }
              ].map(cat => (
                <label key={cat.key} className="flex items-center gap-3 cursor-pointer text-xs">
                  <input
                    type="checkbox"
                    checked={!disabledCategories.includes(cat.key)}
                    onChange={() => handleToggleCategory(cat.key)}
                    className="h-3.5 w-3.5 rounded border-charcoal/20 text-primary"
                  />
                  <span>{cat.label}</span>
                </label>
              ))}
            </div>
          </div>

          <div className="pt-4 border-t border-charcoal/5">
            <Button type="submit" variant="primary" disabled={prefLoading}>
              {prefLoading ? "Saving Settings..." : "Save Preferences"}
            </Button>
          </div>
        </form>
      )}
    </main>
  );
}
