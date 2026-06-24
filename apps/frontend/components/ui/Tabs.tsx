// apps/frontend/components/ui/Tabs.tsx

"use client";

import React from "react";
import { cn } from "../../lib/utils";

export interface TabItem {
  id: string;
  label: string;
}

export interface TabsProps {
  items: TabItem[];
  activeTabId: string;
  onChange: (tabId: string) => void;
  className?: string;
}

export const Tabs: React.FC<TabsProps> = ({ items, activeTabId, onChange, className }) => {
  return (
    <div className={cn("flex border-b border-charcoal/10 dark:border-cream/10", className)}>
      <nav className="flex space-x-6 overflow-x-auto scrollbar-none" aria-label="Tabs">
        {items.map((tab) => {
          const isActive = tab.id === activeTabId;
          return (
            <button
              key={tab.id}
              onClick={() => onChange(tab.id)}
              className={cn(
                "py-3.5 px-1 border-b-2 border-transparent text-sm sm:text-base font-semibold tracking-wide transition-all whitespace-nowrap focus:outline-none",
                {
                  "border-primary text-primary dark:border-cream dark:text-cream": isActive,
                  "text-charcoal/60 dark:text-cream/60 hover:text-charcoal dark:hover:text-cream hover:border-charcoal/20 dark:hover:border-cream/20": !isActive,
                }
              )}
              aria-current={isActive ? "page" : undefined}
            >
              {tab.label}
            </button>
          );
        })}
      </nav>
    </div>
  );
};
