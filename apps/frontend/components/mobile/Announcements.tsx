"use client";

import { useState } from "react";

interface Announcement {
  id: string;
  title: string;
  content: string;
  type: "reunion" | "wedding" | "update" | "discovery" | "archive" | "milestone";
  created_at: string;
  created_by: string;
  priority: "high" | "normal" | "low";
}

const MOCK_ANNOUNCEMENTS: Announcement[] = [
  { id: "a1", title: "Annual Family Reunion 2025", content: "Save the date for our annual Patel family gathering on December 25th at the ancestral home.", type: "reunion", created_at: new Date(Date.now() - 86400000).toISOString(), created_by: "Family Council", priority: "high" },
  { id: "a2", title: "Wedding Announcement", content: "Riya Patel and Arjun Mehta are getting married on February 14th, 2026. All family members are invited.", type: "wedding", created_at: new Date(Date.now() - 172800000).toISOString(), created_by: "Priya Patel", priority: "high" },
  { id: "a3", title: "Archive Update: 50 Photos Added", content: "The 1985 family reunion album has been digitized and added to the archive.", type: "archive", created_at: new Date(Date.now() - 345600000).toISOString(), created_by: "Neha Patel", priority: "normal" },
];

export function Announcements() {
  const [announcements] = useState(MOCK_ANNOUNCEMENTS);

  return (
    <div className="space-y-3">
      <h3 className="text-xs font-bold text-text uppercase tracking-wider">Announcements</h3>
      {announcements.map((a) => (
        <div key={a.id} className="bg-bg-card border border-border rounded-xl p-4">
          <div className="flex items-start gap-3">
            <div className={`w-2 h-2 rounded-full mt-1.5 shrink-0 ${
              a.priority === "high" ? "bg-red-500" : a.priority === "normal" ? "bg-amber-500" : "bg-slate-500"
            }`} />
            <div className="flex-1">
              <div className="flex items-center justify-between gap-2">
                <h4 className="text-sm font-bold text-text">{a.title}</h4>
                <span className="text-[10px] text-text-muted shrink-0">
                  {new Date(a.created_at).toLocaleDateString()}
                </span>
              </div>
              <p className="text-xs text-text-secondary mt-1">{a.content}</p>
              <span className="text-[10px] text-text-muted mt-1 block">Posted by {a.created_by}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

export function AnnouncementsCenter() {
  const [announcements] = useState(MOCK_ANNOUNCEMENTS);
  const [filter, setFilter] = useState<string>("all");

  const filtered = filter === "all" ? announcements : announcements.filter((a) => a.type === filter);

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold font-display text-text mb-1">Announcements</h1>
      <p className="text-sm text-text-secondary mb-6">Family updates, events, and important news</p>

      <div className="flex gap-2 mb-4 overflow-x-auto">
        {["all", "reunion", "wedding", "update", "discovery", "archive", "milestone"].map((t) => (
          <button key={t} onClick={() => setFilter(t)}
            className={`text-xs px-3 py-1.5 rounded-full whitespace-nowrap ${
              filter === t ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border"
            }`}>
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {filtered.map((a) => (
          <div key={a.id} className="bg-bg-card border border-border rounded-xl p-4 hover:shadow-md transition-shadow">
            <div className="flex items-start gap-3">
              <div className={`w-2 h-2 rounded-full mt-1.5 shrink-0 ${
                a.priority === "high" ? "bg-red-500" : a.priority === "normal" ? "bg-amber-500" : "bg-slate-500"
              }`} />
              <div className="flex-1">
                <div className="flex items-center justify-between gap-2">
                  <h2 className="font-bold text-text">{a.title}</h2>
                  <span className="text-[10px] text-text-muted">{new Date(a.created_at).toLocaleDateString()}</span>
                </div>
                <p className="text-sm text-text-secondary mt-1">{a.content}</p>
                <div className="flex items-center gap-2 mt-2">
                  <span className="text-[10px] text-text-muted">By {a.created_by}</span>
                  <span className={`text-[10px] px-2 py-0.5 rounded-full ${
                    a.priority === "high" ? "bg-red-500/10 text-red-500" : "bg-slate-500/10 text-slate-400"
                  }`}>{a.priority}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
