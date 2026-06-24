"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, MasterTimeline, TimelineEntry } from "../../../types";

const EVENT_TYPE_COLORS: Record<string, string> = {
  birth: "bg-green-500/10 text-green-600 border-green-200",
  death: "bg-gray-500/10 text-gray-600 border-gray-200",
  marriage: "bg-pink-500/10 text-pink-600 border-pink-200",
  migration: "bg-amber-500/10 text-amber-600 border-amber-200",
  business: "bg-blue-500/10 text-blue-600 border-blue-200",
  achievement: "bg-purple-500/10 text-purple-600 border-purple-200",
  award: "bg-yellow-500/10 text-yellow-600 border-yellow-200",
  story: "bg-indigo-500/10 text-indigo-600 border-indigo-200",
  recipe: "bg-orange-500/10 text-orange-600 border-orange-200",
  tradition: "bg-teal-500/10 text-teal-600 border-teal-200",
  festival: "bg-rose-500/10 text-rose-600 border-rose-200",
  education: "bg-cyan-500/10 text-cyan-600 border-cyan-200",
  graduation: "bg-cyan-500/10 text-cyan-600 border-cyan-200",
  retirement: "bg-slate-500/10 text-slate-600 border-slate-200",
  reunion: "bg-emerald-500/10 text-emerald-600 border-emerald-200",
  milestone: "bg-violet-500/10 text-violet-600 border-violet-200",
};

const EVENT_TYPE_ICONS: Record<string, string> = {
  birth: "✨", death: "🕊", marriage: "💍", migration: "🧭",
  business: "🏢", achievement: "🏆", award: "🎖", story: "📖",
  recipe: "🍳", tradition: "🎭", festival: "🎉", education: "📚",
  graduation: "🎓", retirement: "🌅", reunion: "🤝", milestone: "⭐",
  family_event: "📅", property: "🏠", custom: "📌",
};

export default function TimelinePage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [timeline, setTimeline] = useState<MasterTimeline | null>(null);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");
  const [decadeFilter, setDecadeFilter] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<TimelineEntry[] | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then((fams) => {
      setFamilies(fams);
      if (fams.length > 0) setActiveFamilyId(fams[0].id);
    }).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!activeFamilyId) return;
    setLoading(true);
    const params: any = {};
    if (filter !== "all") params.event_type = filter;
    if (decadeFilter !== "all") params.decade = parseInt(decadeFilter);
    familyService.getMasterTimeline(activeFamilyId, params)
      .then(setTimeline)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, filter, decadeFilter]);

  const handleSearch = async () => {
    if (!activeFamilyId || !searchQuery.trim()) {
      setSearchResults(null);
      return;
    }
    const results = await familyService.searchTimeline(activeFamilyId, searchQuery);
    setSearchResults(results);
  };

  const entries = searchResults !== null ? searchResults : (timeline?.entries || []);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 rounded" />
            <div className="h-10 w-full bg-charcoal/10 rounded" />
            <div className="space-y-6">{[1, 2, 3, 4, 5].map((i) => <div key={i} className="h-24 bg-charcoal/10 rounded-xl" />)}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-8">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div>
              <h1 className="text-3xl font-bold font-display text-text">Family Timeline</h1>
              <p className="text-text-secondary mt-1">
                {families[0]?.name ? `The complete history of the ${families[0].name}` : "Family history through time"}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Search timeline..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                className="px-3 py-2 rounded-lg border border-border bg-bg-card text-sm text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 w-48"
              />
              <button onClick={handleSearch} className="px-3 py-2 rounded-lg bg-primary text-white text-sm font-medium hover:bg-primary-600 transition-colors">
                Search
              </button>
              {searchResults !== null && (
                <button onClick={() => { setSearchResults(null); setSearchQuery(""); }} className="px-3 py-2 rounded-lg border border-border text-text-secondary text-sm hover:text-text transition-colors">
                  Clear
                </button>
              )}
            </div>
          </div>
        </div>

        <div className="flex gap-2 mb-6 flex-wrap">
          <button
            onClick={() => setFilter("all")}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${filter === "all" ? "bg-primary text-white" : "bg-bg-card border border-border text-text-secondary hover:text-text"}`}
          >
            All Events
          </button>
          {timeline?.event_types?.filter((t) => t !== "all").map((t) => (
            <button
              key={t}
              onClick={() => setFilter(t)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium capitalize transition-colors ${
                filter === t ? "bg-primary text-white" : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {t.replace("_", " ")}
            </button>
          ))}
        </div>

        {timeline && timeline.decades.length > 0 && (
          <div className="flex gap-2 mb-8 flex-wrap">
            <button
              onClick={() => setDecadeFilter("all")}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${decadeFilter === "all" ? "bg-primary/10 text-primary" : "bg-bg-card border border-border text-text-muted hover:text-text"}`}
            >
              All Decades
            </button>
            {timeline.decades.map((d) => (
              <button
                key={d}
                onClick={() => setDecadeFilter(d)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                  decadeFilter === d ? "bg-primary/10 text-primary" : "bg-bg-card border border-border text-text-muted hover:text-text"
                }`}
              >
                {d}s
              </button>
            ))}
          </div>
        )}

        {entries.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">📜</div>
            <p className="text-text-muted text-sm">No timeline events found.</p>
          </div>
        ) : (
          <div className="relative">
            <div className="absolute left-[19px] top-0 bottom-0 w-0.5 bg-border hidden sm:block" />
            <div className="space-y-0">
              {entries.map((entry, idx) => {
                const yearLabel = entry.event_year ? String(entry.event_year) : entry.event_date || "";
                const showYearLabel = idx === 0 || entries[idx - 1]?.event_year !== entry.event_year;
                return (
                  <div key={`${entry.source}-${entry.id}`} className="relative pb-6">
                    {entry.event_year && showYearLabel && (
                      <div className="sticky top-20 z-10 bg-bg/90 backdrop-blur-sm py-2 mb-2">
                        <span className="text-lg font-bold font-display text-text">
                          {entry.event_year}
                        </span>
                      </div>
                    )}
                    <div className="flex items-start gap-4 group">
                      <div className="hidden sm:flex flex-col items-center shrink-0">
                        <div className={`w-10 h-10 rounded-full flex items-center justify-center text-lg border-2 border-bg shadow-sm ${
                          entry.is_highlighted ? "bg-primary text-white" : "bg-bg-card text-text-muted"
                        }`}>
                          {EVENT_TYPE_ICONS[entry.event_type] || "📌"}
                        </div>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className={`rounded-xl border p-5 transition-all hover:shadow-md ${
                          entry.is_highlighted ? "border-primary/30 bg-primary/[0.02]" : "border-border bg-bg-card"
                        }`}>
                          <div className="flex items-start justify-between gap-3 mb-2">
                            <h3 className="text-base font-bold font-display text-text">{entry.title}</h3>
                            <span className={`shrink-0 px-2 py-0.5 rounded-full text-xs font-medium capitalize border ${
                              EVENT_TYPE_COLORS[entry.event_type] || "bg-bg-muted text-text-muted border-border"
                            }`}>
                              {entry.event_type.replace("_", " ")}
                            </span>
                          </div>
                          {entry.description && (
                            <p className="text-sm text-text-secondary leading-relaxed mb-3 line-clamp-2">{entry.description}</p>
                          )}
                          <div className="flex flex-wrap items-center gap-3 text-xs text-text-muted">
                            {entry.source !== "timeline" && (
                              <span className={`px-1.5 py-0.5 rounded bg-bg-muted capitalize`}>
                                {entry.source}
                              </span>
                            )}
                            {entry.linked_members && entry.linked_members.length > 0 && (
                              <span>{entry.linked_members.length} member{entry.linked_members.length !== 1 ? "s" : ""}</span>
                            )}
                            {entry.linked_stories && entry.linked_stories.length > 0 && (
                              <span>{entry.linked_stories.length} stor{entry.linked_stories.length !== 1 ? "ies" : "y"}</span>
                            )}
                            {entry.linked_documents && entry.linked_documents.length > 0 && (
                              <span>{entry.linked_documents.length} document{entry.linked_documents.length !== 1 ? "s" : ""}</span>
                            )}
                            {entry.linked_recipes && entry.linked_recipes.length > 0 && (
                              <span>{entry.linked_recipes.length} recipe{entry.linked_recipes.length !== 1 ? "s" : ""}</span>
                            )}
                            {entry.created_by_relationship && (
                              <span className="text-primary text-xs font-medium">
                                Shared by {entry.created_by_relationship}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
