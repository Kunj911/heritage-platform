import React from "react";
import { cn } from "../../lib/utils";

interface MetricCardProps {
  title: string;
  value: number | string;
  change?: {
    value: number;
    type: "increase" | "decrease" | "neutral";
  };
  icon?: React.ReactNode;
  className?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  change,
  icon,
  className,
}) => {
  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 shadow-sm hover:shadow-md transition-all duration-300 glass-panel bg-white/5",
        className
      )}
    >
      <div className="flex justify-between items-start">
        <div className="space-y-2">
          <p className="text-xs uppercase tracking-wider text-charcoal/65 dark:text-cream/65 font-display font-medium">
            {title}
          </p>
          <h4 className="text-3xl font-bold font-display text-primary dark:text-cream leading-none">
            {typeof value === "number" ? value.toLocaleString() : value}
          </h4>
        </div>
        {icon && (
          <div className="p-3 bg-secondary/10 dark:bg-secondary/20 text-secondary rounded-lg">
            {icon}
          </div>
        )}
      </div>

      {change && (
        <div className="flex items-center gap-1.5 pt-4 text-xs font-semibold">
          <span
            className={cn(
              "px-1.5 py-0.5 rounded border uppercase tracking-wider",
              change.type === "increase"
                ? "bg-accent/20 text-accent border-accent/30"
                : change.type === "decrease"
                ? "bg-alert/20 text-alert border-alert/30"
                : "bg-charcoal/20 text-charcoal border-charcoal/30 dark:bg-cream/20 dark:text-cream dark:border-cream/30"
            )}
          >
            {change.type === "increase" ? "+" : change.type === "decrease" ? "-" : ""}
            {Math.abs(change.value)}%
          </span>
          <span className="text-charcoal/50 dark:text-cream/50">vs last month</span>
        </div>
      )}
    </div>
  );
};
