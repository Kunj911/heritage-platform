// apps/frontend/app/moderation/audit/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useAuditStore } from "../../../stores/audit";
import { Badge } from "../../../components/ui/Badge";

export default function AuditViewerPage() {
  const { logs, fetchAuditLogs, isLoading } = useAuditStore();
  const [actionFilter, setActionFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    fetchAuditLogs();
  }, [fetchAuditLogs]);

  const filteredLogs = logs.filter(log => {
    const matchesAction = actionFilter === "all" ? true : log.event === actionFilter;
    const matchesSearch = log.actor.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          JSON.stringify(log.metadata_json).toLowerCase().includes(searchQuery.toLowerCase());
    return matchesAction && matchesSearch;
  });

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Header */}
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Governance Audit Trail
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
          Trace security access, verification approvals, moderator determinations, and publication rollbacks.
        </p>
      </div>

      {/* Filter and Search */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-4 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream/50 dark:bg-charcoal/50 backdrop-blur-sm">
        <div className="md:col-span-2">
          <input
            type="text"
            placeholder="Search actor email, metadata..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-3.5 pr-3.5 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
          />
        </div>

        <div>
          <select
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            className="w-full px-3 py-2 text-sm border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
          >
            <option value="all">All Events</option>
            <option value="approved">Approved</option>
            <option value="changes_requested">Changes Requested</option>
            <option value="verification_completed">Verification Completed</option>
            <option value="published">Published</option>
          </select>
        </div>
      </div>

      {/* Audit Log Table */}
      {isLoading ? (
        <div className="text-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto mb-2"></div>
          <span className="text-sm text-charcoal/60 dark:text-cream/60">Fetching audit event trail...</span>
        </div>
      ) : filteredLogs.length > 0 ? (
        <div className="border rounded-lg overflow-x-auto border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
          <table className="w-full text-left text-sm border-collapse">
            <thead>
              <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                <th className="p-4">Actor</th>
                <th className="p-4">Action Event</th>
                <th className="p-4">Metadata Payload Details</th>
                <th className="p-4">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
              {filteredLogs.map((log) => (
                <tr key={log.id} className="hover:bg-primary/5 dark:hover:bg-cream/5 transition-colors">
                  <td className="p-4 font-semibold text-xs">{log.actor}</td>
                  <td className="p-4">
                    <Badge variant={log.event === "approved" || log.event === "published" ? "accent" : log.event === "changes_requested" ? "alert" : "primary"}>
                      {log.event.replace("_", " ")}
                    </Badge>
                  </td>
                  <td className="p-4 text-xs font-mono text-charcoal/70 dark:text-cream/70">
                    {JSON.stringify(log.metadata_json)}
                  </td>
                  <td className="p-4 text-xs font-mono text-charcoal/50 dark:text-cream/50">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="text-center py-16 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
          <p className="text-sm text-charcoal/50 dark:text-cream/50">No matching audit events found.</p>
        </div>
      )}
    </main>
  );
}
