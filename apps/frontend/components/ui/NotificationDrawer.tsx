// apps/frontend/components/ui/NotificationDrawer.tsx

"use client";

import React from "react";
import { useNotificationStore } from "../../stores/notification";
import Link from "next/link";
import { useRouter } from "next/navigation";

interface NotificationDrawerProps {
  onClose: () => void;
}

export const NotificationDrawer: React.FC<NotificationDrawerProps> = ({ onClose }) => {
  const router = useRouter();
  const { notifications, markAsRead, markAllAsRead } = useNotificationStore();

  const recentNotifications = notifications.slice(0, 5);

  const handleItemClick = (id: string, actionUrl?: string) => {
    markAsRead(id);
    onClose();
    if (actionUrl) {
      router.push(actionUrl);
    }
  };

  return (
    <div className="p-4 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-xl glass-panel text-left max-h-[420px] flex flex-col justify-between overflow-hidden">
      {/* Header */}
      <div className="flex justify-between items-center pb-2 border-b border-charcoal/5 dark:border-cream/5 mb-2">
        <span className="text-sm font-bold text-primary dark:text-cream">Notifications</span>
        <button
          onClick={() => markAllAsRead()}
          className="text-[10px] font-bold text-secondary hover:text-primary transition-colors focus:outline-none"
        >
          Mark all read
        </button>
      </div>

      {/* List */}
      <div className="flex-1 overflow-y-auto divide-y divide-charcoal/5 dark:divide-cream/5 max-h-[300px] pr-1">
        {recentNotifications.length > 0 ? (
          recentNotifications.map((item) => (
            <div
              key={item.id}
              onClick={() => handleItemClick(item.id, item.action_url)}
              className={`py-3 flex gap-3 cursor-pointer items-start hover:bg-primary/5 transition-colors p-2 rounded ${
                item.status === "unread" ? "bg-primary/5" : ""
              }`}
            >
              {/* Unread blue status dot */}
              {item.status === "unread" && (
                <span className="h-2 w-2 rounded-full bg-secondary mt-1.5 shrink-0" />
              )}
              <div className="flex-1 min-w-0 space-y-0.5">
                <span className="font-bold text-xs text-charcoal dark:text-cream block truncate">
                  {item.title}
                </span>
                <p className="text-[11px] text-charcoal/60 dark:text-cream/60 line-clamp-2 leading-relaxed">
                  {item.message}
                </p>
                <span className="text-[9px] text-charcoal/40 dark:text-cream/40 block">
                  {new Date(item.created_at).toLocaleDateString()}
                </span>
              </div>
            </div>
          ))
        ) : (
          <div className="text-center py-12 text-xs text-charcoal/40 dark:text-cream/40 italic">
            No notifications found.
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="pt-2.5 border-t border-charcoal/5 dark:border-cream/5 text-center mt-2">
        <Link
          href="/notifications"
          onClick={onClose}
          className="text-xs font-bold text-secondary hover:text-primary transition-colors block"
        >
          View All Notifications
        </Link>
      </div>
    </div>
  );
};
