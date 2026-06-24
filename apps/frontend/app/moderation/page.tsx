// apps/frontend/app/moderation/page.tsx

"use client";

import React, { useEffect } from "react";
import { useModerationStore } from "../../stores/moderation";
import { useAuthStore } from "../../stores/auth";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Button } from "../../components/ui/Button";

export default function ModerationDashboardPage() {
  const { user } = useAuthStore();
  const { stats, queue, fetchQueue, isLoading } = useModerationStore();

  useEffect(() => {
    fetchQueue();
  }, [fetchQueue]);

  const widgets = [
    { label: "Pending Reviews", count: stats.pendingReviews, color: "text-secondary border-secondary/20 bg-secondary/5" },
    { label: "Pending Verifications", count: stats.pendingVerifications, color: "text-primary border-primary/20 bg-primary/5" },
    { label: "Approved Today", count: stats.approvedToday, color: "text-accent border-accent/20 bg-accent/5" },
    { label: "Rejected Today", count: stats.rejectedToday, color: "text-alert border-alert/20 bg-alert/5" },
    { label: "Publications Pending", count: stats.publicationsPending, color: "text-charcoal dark:text-cream border-charcoal/20 bg-charcoal/5 dark:bg-cream/5" }
  ];

  const recentItems = queue.slice(0, 3);

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10 text-left flex-1">
      {/* Header */}
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Governance Dashboard
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
          Monitor contribution workloads, review queues, verification status, and publish approved catalog changes.
        </p>
      </div>

      {/* Widgets Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6">
        {widgets.map((widget, idx) => (
          <div
            key={idx}
            className={`p-6 rounded-lg border shadow-sm flex flex-col justify-between space-y-3 glass-panel hover:scale-102 transition-transform duration-200 ${widget.color}`}
          >
            <span className="text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
              {widget.label}
            </span>
            <span className="text-3xl sm:text-4xl font-bold font-display block">
              {isLoading ? "..." : widget.count}
            </span>
          </div>
        ))}
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Recent queue items list */}
        <div className="lg:col-span-2 p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
          <div className="flex justify-between items-center pb-2 border-b border-charcoal/5 dark:border-cream/5">
            <h2 className="text-lg font-bold text-primary dark:text-cream">Recent Queue Submissions</h2>
            <Link href="/moderation/queue" className="text-xs font-semibold text-secondary hover:text-primary transition-colors">
              Go to Queue
            </Link>
          </div>

          {isLoading ? (
            <div className="space-y-4 animate-pulse">
              <div className="h-12 bg-charcoal/10 rounded w-full"></div>
              <div className="h-12 bg-charcoal/10 rounded w-full"></div>
            </div>
          ) : recentItems.length > 0 ? (
            <div className="divide-y divide-charcoal/5 dark:divide-cream/5">
              {recentItems.map((item) => (
                <div key={item.id} className="py-4 flex justify-between items-center gap-4 first:pt-0 last:pb-0">
                  <div className="space-y-1">
                    <span className="font-bold text-sm text-charcoal dark:text-cream block">{item.title}</span>
                    <div className="flex items-center gap-2 text-xs text-charcoal/50 dark:text-cream/50">
                      <span>{item.heritage_type.toUpperCase()}</span>
                      <span>•</span>
                      <span>Proposer: {item.payload?.contributor?.email || "contributor@fittree.org"}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className={`px-2 py-0.5 rounded text-[9px] font-bold uppercase border tracking-wider ${
                      item.status === "submitted" 
                        ? "bg-primary/10 text-primary border-primary/20" 
                        : "bg-secondary/10 text-secondary border-secondary/20"
                    }`}>
                      {item.status.replace("_", " ")}
                    </span>
                    <Link href={`/moderation/contributions/${item.id}`}>
                      <Button variant="outline" size="sm">
                        Review
                      </Button>
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 text-sm text-charcoal/50 dark:text-cream/50">
              No pending items in moderation queue.
            </div>
          )}
        </div>

        {/* Sidebar activity status panel */}
        <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
          <h2 className="text-lg font-bold text-primary dark:text-cream border-b border-charcoal/5 dark:border-cream/5 pb-2">
            Governance Overview
          </h2>
          
          <div className="space-y-4 text-xs sm:text-sm text-charcoal/70 dark:text-cream/70 leading-relaxed">
            <div className="space-y-1">
              <span className="font-bold block text-primary dark:text-cream">Queue Health Meter</span>
              <div className="flex items-center gap-3">
                <div className="flex-1 bg-charcoal/10 rounded-full h-2">
                  <div className="bg-accent h-2 rounded-full" style={{ width: "85%" }} />
                </div>
                <span className="font-semibold text-xs text-accent">85% Safe</span>
              </div>
            </div>

            <div className="pt-2 space-y-3">
              <span className="font-bold block text-primary dark:text-cream">Reviewer Workloads</span>
              <ul className="space-y-2 text-xs">
                <li className="flex justify-between">
                  <span>Aarav Sharma (Researcher)</span>
                  <span className="font-semibold text-secondary">2 active</span>
                </li>
                <li className="flex justify-between">
                  <span>Deepa Patel (Researcher)</span>
                  <span className="font-semibold text-secondary">1 active</span>
                </li>
                <li className="flex justify-between">
                  <span>Aditi Rao (Moderator)</span>
                  <span className="font-semibold text-secondary">3 approvals today</span>
                </li>
              </ul>
            </div>

            <div className="pt-4 flex gap-2">
              <Link href="/moderation/audit" className="flex-1">
                <Button variant="outline" size="sm" className="w-full text-xs py-2">
                  🛡️ View Audits
                </Button>
              </Link>
              <Link href="/moderation/publications" className="flex-1">
                <Button variant="outline" size="sm" className="w-full text-xs py-2">
                  🚀 Publications
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
