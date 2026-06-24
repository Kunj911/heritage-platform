"use client";

import React, { useEffect } from "react";
import { useAnalyticsStore } from "@/stores/analytics";
import { StatTable } from "@/components/admin/StatTable";

export default function AuditTrailPage() {
  const { auditAnalytics, isLoading, fetchAuditAnalytics } = useAnalyticsStore();

  useEffect(() => {
    fetchAuditAnalytics();
  }, []);

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          Audit Trails & Security Logs
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          Trace administrator actions, access authorization changes, and publication events.
        </p>
      </div>

      {isLoading && (
        <div className="flex justify-center py-16">
          <div className="h-8 w-8 border-3 border-secondary border-t-transparent rounded-full animate-spin"></div>
        </div>
      )}

      {!isLoading && auditAnalytics && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
              <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                User Actions (Today)
              </p>
              <h5 className="text-xl font-bold mt-1">{auditAnalytics.user_actions_today}</h5>
            </div>
            <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
              <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                Admin Actions (Today)
              </p>
              <h5 className="text-xl font-bold mt-1 text-primary">{auditAnalytics.admin_actions_today}</h5>
            </div>
            <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
              <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                Role Updates (Week)
              </p>
              <h5 className="text-xl font-bold mt-1">{auditAnalytics.permission_changes_week}</h5>
            </div>
            <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
              <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                Publications (Week)
              </p>
              <h5 className="text-xl font-bold mt-1 text-accent">{auditAnalytics.publication_actions_week}</h5>
            </div>
          </div>

          <StatTable
            title="System Access Security Events"
            data={auditAnalytics.recent_events}
            columns={[
              { header: "Event ID", accessorKey: "id", className: "font-mono text-xs" },
              { header: "Action Type", accessorKey: "event_type", className: "uppercase font-semibold text-primary" },
              { header: "User UUID", accessorKey: (row) => row.user_id || "System Triggered", className: "font-mono text-xs" },
              { header: "Logged Timestamp", accessorKey: (row) => new Date(row.created_at).toLocaleString() },
            ]}
          />
        </div>
      )}
    </div>
  );
}
