// apps/frontend/components/ui/Toast.tsx

"use client";

import React from "react";
import { useUIStore, Toast as ToastType } from "../../stores/ui";
import { cn } from "../../lib/utils";

export const Toast: React.FC<ToastType> = ({ id, type, message }) => {
  const removeToast = useUIStore((state) => state.removeToast);

  return (
    <div
      className={cn(
        "flex items-center justify-between gap-4 p-4 rounded-md shadow-lg border text-sm max-w-sm w-full animate-slide-in pointer-events-auto bg-bg-card",
        {
          "border-accent/30 text-text": type === "success",
          "border-red-300 text-text": type === "error",
          "border-secondary/30 text-text": type === "warning",
          "border-border text-text": type === "info",
        }
      )}
    >
      <div className="flex items-center gap-2.5">
        {type === "success" && (
          <span className="text-accent">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M5 13l4 4L19 7" />
            </svg>
          </span>
        )}
        {type === "error" && (
          <span className="text-alert">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </span>
        )}
        {type === "warning" && (
          <span className="text-secondary">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </span>
        )}
        {type === "info" && (
          <span className="text-primary">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </span>
        )}
        <span className="font-semibold text-text">{message}</span>
      </div>

      <button
        onClick={() => removeToast(id)}
        className="p-1 rounded text-text-muted hover:text-text transition-colors"
      >
        <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>
  );
};

export const ToastContainer: React.FC = () => {
  const toasts = useUIStore((state) => state.toasts);

  return (
    <div className="fixed bottom-5 right-5 z-[100] flex flex-col gap-2 pointer-events-none max-w-sm w-full">
      {toasts.map((toast) => (
        <Toast key={toast.id} {...toast} />
      ))}
    </div>
  );
};
