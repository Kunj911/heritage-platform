"use client";

import React, { useEffect } from "react";
import { useMilestoneStore } from "../../../stores/milestone";
import { MilestoneCard } from "../../../components/dashboard/MilestoneCard";
import Link from "next/link";

export default function MilestonesPage() {
  const { data, isLoading, error, fetchProgress } = useMilestoneStore();

  useEffect(() => {
    fetchProgress();
  }, [fetchProgress]);

  const achievedById = new Map(
    (data?.achieved || []).map((a) => [a.milestone_id, a])
  );

  const grouped = (data?.milestones || []).reduce(
    (acc, m) => {
      const cat = m.category || "other";
      if (!acc[cat]) acc[cat] = [];
      acc[cat].push(m);
      return acc;
    },
    {} as Record<string, NonNullable<typeof data>["milestones"]>
  );

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div className="flex items-center gap-2 text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase tracking-wider">
        <Link href="/dashboard" className="hover:text-secondary transition-colors">
          Dashboard
        </Link>
        <span>/</span>
        <span className="text-charcoal dark:text-cream">Milestones</span>
      </div>

      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            Milestones & Progress
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Track your contributions and unlock achievements.
            {data && (
              <span className="ml-2 font-semibold text-secondary">
                {data.total_achieved} / {data.total_milestones} completed
              </span>
            )}
          </p>
        </div>
      </div>

      {isLoading && (
        <div className="animate-pulse space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-24 bg-charcoal/10 dark:bg-cream/10 rounded-lg" />
          ))}
        </div>
      )}

      {error && (
        <div className="p-4 bg-alert/10 border border-alert/20 rounded-lg text-sm text-alert">
          {error}
        </div>
      )}

      {!isLoading && !error && data && (
        <div className="space-y-8">
          {Object.entries(grouped).map(([category, milestones]) => (
            <div key={category} className="space-y-3">
              <h2 className="text-lg font-bold text-primary dark:text-cream capitalize">
                {category}
              </h2>
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {milestones.map((m) => (
                  <MilestoneCard
                    key={m.id}
                    milestone={m}
                    achieved={achievedById.get(m.id)}
                  />
                ))}
              </div>
            </div>
          ))}

          {data.milestones.length === 0 && (
            <div className="text-center py-16 border rounded-lg">
              <p className="text-sm text-charcoal/60 dark:text-cream/60">
                No milestones defined yet.
              </p>
            </div>
          )}
        </div>
      )}
    </main>
  );
}
