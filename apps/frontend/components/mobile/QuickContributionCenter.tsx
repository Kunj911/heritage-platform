"use client";

import { useState } from "react";
import Link from "next/link";

interface QuickAction {
  id: string;
  label: string;
  icon: string;
  color: string;
  href: string;
  description: string;
}

const QUICK_ACTIONS: QuickAction[] = [
  { id: "story", label: "Story", icon: "→", color: "bg-amber-500", href: "/dashboard/contributions/new?type=story", description: "Share a family story" },
  { id: "recipe", label: "Recipe", icon: "←", color: "bg-emerald-500", href: "/dashboard/contributions/new?type=recipe", description: "Add a family recipe" },
  { id: "photo", label: "Photo", icon: "⊞", color: "bg-sky-500", href: "/dashboard/contributions/new?type=photo", description: "Upload a photo" },
  { id: "event", label: "Event", icon: "★", color: "bg-violet-500", href: "/dashboard/contributions/new?type=event", description: "Create an event" },
  { id: "migration", label: "Migration", icon: "→", color: "bg-orange-500", href: "/dashboard/contributions/new?type=migration", description: "Record migration" },
  { id: "archive", label: "Archive", icon: "▣", color: "bg-slate-500", href: "/dashboard/contributions/new?type=archive", description: "Upload to archive" },
];

export function QuickContributionFAB() {
  const [open, setOpen] = useState(false);

  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end gap-3">
      {open && (
        <div className="flex flex-col gap-2 mb-2">
          {QUICK_ACTIONS.map((action) => (
            <Link key={action.id} href={action.href}
              onClick={() => setOpen(false)}
              className="flex items-center gap-3 px-4 py-2.5 rounded-xl bg-bg-card border border-border shadow-lg hover:shadow-xl transition-all text-sm group"
            >
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-bold ${action.color}`}>
                {action.icon}
              </div>
              <div>
                <div className="font-bold text-text">{action.label}</div>
                <div className="text-[10px] text-text-muted">{action.description}</div>
              </div>
            </Link>
          ))}
        </div>
      )}
      <button
        onClick={() => setOpen(!open)}
        className={`w-14 h-14 rounded-full shadow-xl flex items-center justify-center text-2xl text-white transition-transform duration-200 ${
          open ? "bg-red-500 rotate-45" : "bg-primary hover:bg-amber-600"
        }`}
        aria-label={open ? "Close quick add" : "Add memory"}
      >
        +
      </button>
    </div>
  );
}

export function QuickContributionBar() {
  return (
    <div className="bg-bg-card border border-border rounded-xl p-3">
      <p className="text-xs font-bold text-text mb-3 uppercase tracking-wider">Add Memory</p>
      <div className="grid grid-cols-3 gap-2">
        {QUICK_ACTIONS.slice(0, 6).map((action) => (
          <Link key={action.id} href={action.href}
            className="flex flex-col items-center gap-1.5 p-3 rounded-lg bg-bg hover:bg-border/50 transition-colors"
          >
            <div className={`w-9 h-9 rounded-full flex items-center justify-center text-white text-sm font-bold ${action.color}`}>
              {action.icon}
            </div>
            <span className="text-[10px] font-medium text-text truncate">{action.label}</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
