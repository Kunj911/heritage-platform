"use client";

import React from "react";
import { SystemHealthResponse, ComponentHealth } from "@/services/admin";
import { cn } from "../../lib/utils";

interface SystemHealthWidgetProps {
  health: SystemHealthResponse | null;
  onRefresh?: () => void;
  isLoading?: boolean;
}

export const SystemHealthWidget: React.FC<SystemHealthWidgetProps> = ({
  health,
  onRefresh,
  isLoading,
}) => {
  const getStatusStyle = (status: string) => {
    switch (status) {
      case "healthy":
        return {
          bg: "bg-accent/10 dark:bg-accent/20",
          text: "text-accent",
          border: "border-accent/30",
          pulse: "bg-accent",
        };
      case "degraded":
        return {
          bg: "bg-secondary/10 dark:bg-secondary/20",
          text: "text-secondary",
          border: "border-secondary/30",
          pulse: "bg-secondary",
        };
      case "unhealthy":
        return {
          bg: "bg-alert/10 dark:bg-alert/20",
          text: "text-alert",
          border: "border-alert/30",
          pulse: "bg-alert",
        };
      default:
        return {
          bg: "bg-charcoal/10 dark:bg-cream/10",
          text: "text-charcoal/70 dark:text-cream/70",
          border: "border-charcoal/20 dark:border-cream/20",
          pulse: "bg-charcoal/40 dark:bg-cream/40",
        };
    }
  };

  return (
    <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 overflow-hidden shadow-sm glass-panel bg-white/5 p-5 space-y-4">
      <div className="flex justify-between items-center pb-3 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
            System Services Health
          </h4>
          {health && (
            <p className="text-xs text-charcoal/50 dark:text-cream/50">
              Last checked: {new Date(health.checked_at).toLocaleTimeString()}
            </p>
          )}
        </div>

        <div className="flex items-center gap-3">
          {health && (
            <span
              className={cn(
                "px-2.5 py-0.5 text-xs font-semibold rounded border uppercase tracking-wider",
                getStatusStyle(health.overall_status).bg,
                getStatusStyle(health.overall_status).text,
                getStatusStyle(health.overall_status).border
              )}
            >
              {health.overall_status}
            </span>
          )}

          {onRefresh && (
            <button
              onClick={onRefresh}
              disabled={isLoading}
              className="p-1.5 text-charcoal hover:text-primary dark:text-cream dark:hover:text-secondary disabled:opacity-50 transition-colors duration-150"
              title="Run health checks"
            >
              <svg
                className={cn("h-4.5 w-4.5", isLoading && "animate-spin")}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="2"
                  d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 7.89M9 11l3 3L22 4"
                />
              </svg>
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {health?.components.map((comp: ComponentHealth) => {
          const style = getStatusStyle(comp.status);
          return (
            <div
              key={comp.component}
              className="p-3.5 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 flex justify-between items-center"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="relative flex h-2 w-2">
                    {comp.status === "healthy" && (
                      <span className={cn("animate-ping absolute inline-flex h-full w-full rounded-full opacity-75", style.pulse)} />
                    )}
                    <span className={cn("relative inline-flex rounded-full h-2 w-2", style.pulse)} />
                  </span>
                  <span className="text-xs uppercase tracking-wider font-semibold text-charcoal/80 dark:text-cream/80">
                    {comp.component}
                  </span>
                </div>

                {comp.response_time_ms !== null && (
                  <p className="text-[11px] text-charcoal/45 dark:text-cream/45">
                    Latency: {comp.response_time_ms} ms
                  </p>
                )}

                {comp.error_message && (
                  <p className="text-[10px] text-alert font-mono max-w-[200px] truncate" title={comp.error_message}>
                    {comp.error_message}
                  </p>
                )}
              </div>

              <span
                className={cn(
                  "px-2 py-0.5 text-[10px] font-bold rounded uppercase border tracking-wider",
                  style.bg,
                  style.text,
                  style.border
                )}
              >
                {comp.status}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
