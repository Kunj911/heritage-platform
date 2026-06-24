// apps/frontend/app/moderation/verifications/page.tsx

"use client";

import React, { useEffect } from "react";
import { useModerationStore } from "../../../stores/moderation";
import { Badge } from "../../../components/ui/Badge";
import { Button } from "../../../components/ui/Button";
import Link from "next/link";

export default function VerificationWorkspacePage() {
  const { queue, fetchQueue, isLoading } = useModerationStore();

  useEffect(() => {
    fetchQueue();
  }, [fetchQueue]);

  // Contributions requiring accuracy checks (typically those in submitted status)
  const pendingVerifications = queue.filter(
    (item) => item.status === "submitted" || item.status === "under_review"
  );

  const verificationTasks = [
    { label: "Historical Accuracy", icon: "📚" },
    { label: "Location Accuracy", icon: "📍" },
    { label: "Cultural Accuracy", icon: "🎭" },
    { label: "Media Authenticity", icon: "🖼️" },
    { label: "Source Validation", icon: "📎" }
  ];

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Header */}
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Verification Workspace
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
          Perform strict validation checks on historical dates, geographic coordinates, cultural contexts, media authenticity, and bibliography references.
        </p>
      </div>

      {/* Grid of verification task types */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-6">
        {verificationTasks.map((task, idx) => (
          <div key={idx} className="p-4 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal text-center glass-panel shadow-sm space-y-1">
            <span className="text-2xl block">{task.icon}</span>
            <span className="text-xs font-bold block">{task.label}</span>
          </div>
        ))}
      </div>

      {/* Contributions list */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-primary dark:text-cream pb-1 border-b border-charcoal/5 dark:border-cream/5">
          Pending Verification Tasks ({pendingVerifications.length})
        </h2>

        {isLoading ? (
          <div className="text-center py-16">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto mb-2"></div>
            <span className="text-sm text-charcoal/60 dark:text-cream/60">Loading verification tasks...</span>
          </div>
        ) : pendingVerifications.length > 0 ? (
          <div className="border rounded-lg overflow-hidden border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                  <th className="p-4">Asset Under Audit</th>
                  <th className="p-4">Heritage Type</th>
                  <th className="p-4">Coordinates</th>
                  <th className="p-4">Submitter</th>
                  <th className="p-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
                {pendingVerifications.map((item) => (
                  <tr key={item.id} className="hover:bg-primary/5 dark:hover:bg-cream/5 transition-colors">
                    <td className="p-4">
                      <div className="font-bold text-primary dark:text-cream">{item.title}</div>
                      {item.summary && <p className="text-xs text-charcoal/50 dark:text-cream/50 mt-0.5">{item.summary}</p>}
                    </td>
                    <td className="p-4">
                      <Badge variant={item.heritage_type === "tangible" ? "primary" : "secondary"}>
                        {item.heritage_type}
                      </Badge>
                    </td>
                    <td className="p-4 text-xs font-mono">
                      {item.payload?.location?.latitude && item.payload?.location?.longitude ? (
                        <span>{item.payload.location.latitude}, {item.payload.location.longitude}</span>
                      ) : (
                        <span className="text-charcoal/40 dark:text-cream/40">[None]</span>
                      )}
                    </td>
                    <td className="p-4 text-xs font-semibold">
                      {item.payload?.contributor?.email || "contributor@fittree.org"}
                    </td>
                    <td className="p-4 text-right">
                      <Link href={`/moderation/contributions/${item.id}`}>
                        <Button variant="outline" size="sm">
                          Verify Content
                        </Button>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-20 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
            <span className="text-4xl block mb-2">🔍</span>
            <h4 className="text-sm font-bold text-charcoal/60 dark:text-cream/60">No pending audits</h4>
            <p className="text-xs text-charcoal/40 dark:text-cream/40 mt-1">
              All contributions have passed initial verification checks!
            </p>
          </div>
        )}
      </div>
    </main>
  );
}
