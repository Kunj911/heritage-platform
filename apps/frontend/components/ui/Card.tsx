// apps/frontend/components/ui/Card.tsx

import React from "react";
import Link from "next/link";
import { cn } from "../../lib/utils";
import { HeritageAsset } from "../../types";
import { Badge } from "./Badge";

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  asset: HeritageAsset;
  href?: string;
}

export const Card: React.FC<CardProps> = ({ asset, className, href, ...props }) => {
  const CardWrapper = ({ children }: { children: React.ReactNode }) => {
    const defaultClasses = cn(
      "block rounded-lg border border-border overflow-hidden shadow-md hover:shadow-xl hover:-translate-y-0.5 transition-all duration-300 bg-bg-card",
      className
    );
    if (href) {
      return (
        <Link href={href} className={defaultClasses}>
          {children}
        </Link>
      );
    }
    return <div className={defaultClasses} {...props}>{children}</div>;
  };

  const statusColors: Record<string, string> = {
    intact: "bg-accent/20 text-accent border-accent/30",
    endangered: "bg-alert/20 text-alert border-alert/30",
    ruins: "bg-secondary/20 text-secondary border-secondary/30",
    lost: "bg-bg-muted/50 text-text-muted border-border/50",
  };

  return (
    <CardWrapper>
      {/* Thumbnail placeholder */}
      <div className="relative h-48 bg-primary/10 flex items-center justify-center overflow-hidden">
        {/* Render a nice stylized placeholder background with patterns */}
        <div className="absolute inset-0 bg-gradient-to-tr from-primary/20 to-secondary/20" />
        <span className="text-secondary font-display font-semibold uppercase tracking-wider text-xs">
          {asset.heritage_type}
        </span>
        {asset.preservation_status && (
          <div className="absolute top-3 right-3">
            <span className={cn("px-2 py-0.5 text-xs font-semibold rounded border uppercase tracking-wider", statusColors[asset.preservation_status])}>
              {asset.preservation_status}
            </span>
          </div>
        )}
      </div>

      <div className="p-4 space-y-3">
        <div className="flex justify-between items-start gap-2">
          <h3 className="text-base sm:text-lg font-bold text-text leading-tight line-clamp-1">
            {asset.title}
          </h3>
        </div>

        {asset.summary && (
          <p className="text-xs sm:text-sm text-text-secondary line-clamp-2">
            {asset.summary}
          </p>
        )}

        <div className="flex flex-wrap items-center gap-1.5 pt-2">
          {asset.category && (
            <Badge variant="primary">
              {asset.category.name}
            </Badge>
          )}
          {asset.historical_period && (
            <Badge variant="secondary">
              {asset.historical_period.name}
            </Badge>
          )}
        </div>

        {asset.location && (
          <div className="flex items-center gap-1 text-xs text-text-muted pt-1">
            <svg
              className="h-3.5 w-3.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"
              />
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"
              />
            </svg>
            <span className="truncate">
              {asset.location.address || `${asset.location.latitude.toFixed(3)}, ${asset.location.longitude.toFixed(3)}`}
            </span>
          </div>
        )}
      </div>
    </CardWrapper>
  );
};
