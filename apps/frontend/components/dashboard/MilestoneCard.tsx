import React from "react";
import type { MilestoneDefinition, UserMilestone } from "../../stores/milestone";

interface MilestoneCardProps {
  milestone: MilestoneDefinition;
  achieved?: UserMilestone;
  progress?: number;
}

export function MilestoneCard({ milestone, achieved, progress }: MilestoneCardProps) {
  const isAchieved = !!achieved;
  const progressPct = achieved?.progress_pct ?? progress ?? 0;

  return (
    <div
      className={`p-4 rounded-lg border transition-all ${
        isAchieved
          ? "bg-accent/10 border-accent/30"
          : "bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h4 className="text-sm font-bold text-primary dark:text-cream truncate">
            {milestone.name}
          </h4>
          {milestone.description && (
            <p className="text-xs text-charcoal/60 dark:text-cream/60 mt-0.5 line-clamp-2">
              {milestone.description}
            </p>
          )}
        </div>
        {isAchieved && (
          <span className="shrink-0 text-xs font-bold text-accent px-2 py-0.5 rounded-full bg-accent/15 border border-accent/20">
            Achieved
          </span>
        )}
      </div>

      <div className="mt-3">
        <div className="w-full bg-charcoal/10 dark:bg-cream/10 rounded-full h-1.5">
          <div
            className={`h-1.5 rounded-full transition-all duration-500 ${
              isAchieved ? "bg-accent" : "bg-secondary"
            }`}
            style={{ width: `${Math.min(progressPct, 100)}%` }}
          />
        </div>
        <span className="text-[10px] font-semibold text-charcoal/50 dark:text-cream/50 mt-1 block">
          {Math.round(progressPct)}%
        </span>
      </div>
    </div>
  );
}
