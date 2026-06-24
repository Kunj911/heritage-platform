// apps/frontend/components/ui/Badge.tsx

import React from "react";
import { cn } from "../../lib/utils";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "primary" | "secondary" | "accent" | "alert" | "neutral";
}

export const Badge: React.FC<BadgeProps> = ({ children, className, variant = "neutral", ...props }) => {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2 py-0.5 text-xs font-semibold rounded-md border tracking-wide uppercase",
        {
          "bg-primary/10 text-primary border-primary/20": variant === "primary",
          "bg-secondary/10 text-secondary border-secondary/20": variant === "secondary",
          "bg-accent/10 text-accent border-accent/20": variant === "accent",
          "bg-red-50 text-red-600 border-red-200 dark:bg-red-900/20 dark:text-red-400 dark:border-red-800": variant === "alert",
          "bg-bg-muted text-text-secondary border-border": variant === "neutral",
        },
        className
      )}
      {...props}
    >
      {children}
    </span>
  );
};
