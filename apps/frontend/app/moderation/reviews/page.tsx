// apps/frontend/app/moderation/reviews/page.tsx

"use client";

import React, { useEffect } from "react";
import { useModerationStore } from "../../../stores/moderation";
import { useAuthStore } from "../../../stores/auth";
import { Button } from "../../../components/ui/Button";
import { Badge } from "../../../components/ui/Badge";
import Link from "next/link";

export default function AssignedReviewsPage() {
  const { queue, fetchQueue, isLoading } = useModerationStore();
  const { user } = useAuthStore();

  useEffect(() => {
    fetchQueue();
  }, [fetchQueue]);

  // Filter queue for items assigned to this user or general under_review items
  const assignedContributions = queue.filter(
    (item) => item.status === "under_review" || item.reviewer_id === user?.id
  );

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Header */}
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          My Assigned Reviews
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
          Track and submit decisions for contributions assigned specifically to your account.
        </p>
      </div>

      {/* Queue Listing */}
      {isLoading ? (
        <div className="text-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto mb-2"></div>
          <span className="text-sm text-charcoal/60 dark:text-cream/60">Loading reviews...</span>
        </div>
      ) : assignedContributions.length > 0 ? (
        <div className="border rounded-lg overflow-hidden border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
          <table className="w-full text-left text-sm border-collapse">
            <thead>
              <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                <th className="p-4">Contribution Title</th>
                <th className="p-4">Heritage Type</th>
                <th className="p-4">Current Status</th>
                <th className="p-4">Date Assigned</th>
                <th className="p-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
              {assignedContributions.map((item) => (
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
                  <td className="p-4">
                    <Badge variant="secondary">
                      {item.status.replace("_", " ")}
                    </Badge>
                  </td>
                  <td className="p-4 text-xs font-mono text-charcoal/50 dark:text-cream/50">
                    {new Date(item.created_at).toLocaleDateString()}
                  </td>
                  <td className="p-4 text-right">
                    <Link href={`/moderation/contributions/${item.id}`}>
                      <Button variant="primary" size="sm">
                        Submit Decision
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
          <span className="text-4xl block mb-2">✍️</span>
          <h4 className="text-sm font-bold text-charcoal/60 dark:text-cream/60">No reviews assigned</h4>
          <p className="text-xs text-charcoal/40 dark:text-cream/40 mt-1">
            {"You don't have any pending contribution reviews assigned at the moment."}
          </p>
        </div>
      )}
    </main>
  );
}
