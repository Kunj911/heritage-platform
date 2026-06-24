"use client";

import { useState } from "react";
import Link from "next/link";

interface Challenge {
  id: string;
  title: string;
  description: string;
  target: number;
  current: number;
  unit: string;
  icon: string;
  color: string;
  category: "photos" | "stories" | "recipes" | "interviews" | "migrations" | "archive";
}

const MOCK_CHALLENGES: Challenge[] = [
  { id: "c1", title: "Upload 10 Historical Photos", description: "Digitize old family photos before they fade", target: 10, current: 4, unit: "photos", icon: "⊞", color: "bg-sky-500", category: "photos" },
  { id: "c2", title: "Document Grandparents", description: "Record the life stories of your grandparents", target: 2, current: 1, unit: "stories", icon: "→", color: "bg-amber-500", category: "stories" },
  { id: "c3", title: "Record Migration Story", description: "Document how your family migrated between places", target: 1, current: 1, unit: "story", icon: "→", color: "bg-orange-500", category: "migrations" },
  { id: "c4", title: "Complete Family Branch", description: "Fill in all members of a branch with photos and bios", target: 1, current: 0, unit: "branch", icon: "★", color: "bg-violet-500", category: "archive" },
  { id: "c5", title: "Family Recipe Collection", description: "Collect and preserve 5 family recipes", target: 5, current: 2, unit: "recipes", icon: "←", color: "bg-emerald-500", category: "recipes" },
];

export function HeritageChallenges() {
  const [challenges] = useState(MOCK_CHALLENGES);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-xs font-bold text-text uppercase tracking-wider">Preservation Goals</h3>
        <Link href="/dashboard/challenges" className="text-[10px] text-primary hover:underline">View all</Link>
      </div>
      {challenges.slice(0, 3).map((ch) => {
        const pct = Math.round((ch.current / ch.target) * 100);
        return (
          <div key={ch.id} className="bg-bg-card border border-border rounded-xl p-4">
            <div className="flex items-start gap-3">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-bold shrink-0 ${ch.color}`}>
                {ch.icon}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-2">
                  <h4 className="text-sm font-bold text-text truncate">{ch.title}</h4>
                  <span className="text-[10px] font-bold text-primary shrink-0">{ch.current}/{ch.target}</span>
                </div>
                <p className="text-[10px] text-text-muted mt-0.5">{ch.description}</p>
                <div className="mt-2 h-1.5 bg-slate-700 rounded-full overflow-hidden">
                  <div className={`h-full rounded-full transition-all duration-500 ${ch.color}`} style={{ width: `${pct}%` }} />
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function HeritageChallengesPage() {
  const [challenges] = useState(MOCK_CHALLENGES);
  const [cat, setCat] = useState<string>("all");
  const filtered = cat === "all" ? challenges : challenges.filter((c) => c.category === cat);

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold font-display text-text mb-1">Heritage Challenges</h1>
      <p className="text-sm text-text-secondary mb-6">Preservation goals to keep your family history alive</p>

      <div className="flex gap-2 mb-4 overflow-x-auto">
        {["all", "photos", "stories", "recipes", "interviews", "migrations", "archive"].map((t) => (
          <button key={t} onClick={() => setCat(t)}
            className={`text-xs px-3 py-1.5 rounded-full whitespace-nowrap ${
              cat === t ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border"
            }`}>{t.charAt(0).toUpperCase() + t.slice(1)}</button>
        ))}
      </div>

      <div className="space-y-3">
        {filtered.map((ch) => {
          const pct = Math.round((ch.current / ch.target) * 100);
          return (
            <div key={ch.id} className="bg-bg-card border border-border rounded-xl p-5 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-3">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center text-white font-bold shrink-0 ${ch.color}`}>
                  {ch.icon}
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="font-bold text-text">{ch.title}</h3>
                    <span className="text-xs font-bold text-primary">{ch.current}/{ch.target} {ch.unit}</span>
                  </div>
                  <p className="text-sm text-text-secondary mt-1">{ch.description}</p>
                  <div className="mt-3 h-2 bg-slate-700 rounded-full overflow-hidden">
                    <div className={`h-full rounded-full transition-all duration-700 ${ch.color}`} style={{ width: `${pct}%` }} />
                  </div>
                  <p className="text-[10px] text-text-muted mt-1">{pct}% complete</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
