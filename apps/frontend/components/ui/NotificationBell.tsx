// apps/frontend/components/ui/NotificationBell.tsx

"use client";

import React, { useEffect, useState, useRef } from "react";
import { useNotificationStore } from "../../stores/notification";
import { NotificationDrawer } from "./NotificationDrawer";

export const NotificationBell: React.FC = () => {
  const { unreadCount, fetchUnreadCount, fetchNotifications } = useNotificationStore();
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchUnreadCount();
    fetchNotifications();

    // Poll for real-time notification refreshes every 30 seconds
    const interval = setInterval(() => {
      fetchUnreadCount();
    }, 30000);

    return () => clearInterval(interval);
  }, [fetchUnreadCount, fetchNotifications]);

  // Close when clicking outside
  useEffect(() => {
    const handleOutsideClick = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleOutsideClick);
    return () => document.removeEventListener("mousedown", handleOutsideClick);
  }, []);

  return (
    <div className="relative inline-block" ref={containerRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        aria-haspopup="true"
        aria-expanded={isOpen}
        aria-label={`Notifications, ${unreadCount} unread`}
        className="p-2 rounded-md hover:bg-charcoal/5 dark:hover:bg-cream/5 text-charcoal/70 dark:text-cream/70 hover:text-charcoal dark:hover:text-cream transition-colors relative focus:outline-none focus:ring-2 focus:ring-secondary/50"
      >
        <svg
          className="h-5.5 w-5.5"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth="2"
            d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
          />
        </svg>

        {unreadCount > 0 && (
          <span className="absolute top-1 right-1 inline-flex items-center justify-center px-1.5 py-0.5 text-[10px] font-bold leading-none text-cream bg-alert rounded-full transform translate-x-1/4 -translate-y-1/4">
            {unreadCount > 99 ? "99+" : unreadCount}
          </span>
        )}
      </button>

      {/* Slide / Dropdown Drawer Overlay */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 z-50">
          <NotificationDrawer onClose={() => setIsOpen(false)} />
        </div>
      )}
    </div>
  );
};

export default NotificationBell;
