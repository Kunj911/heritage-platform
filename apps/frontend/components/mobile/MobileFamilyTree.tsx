"use client";

import { useState, useMemo } from "react";
import Link from "next/link";
import { useFamilyTreeStore } from "../../stores/family-tree";
import { getRelationshipColor } from "../../app/family/tree/utils/constants";

function getFullName(p: { first_name: string; middle_name?: string | null; last_name?: string | null }) {
  return `${p.first_name}${p.middle_name ? " " + p.middle_name : ""} ${p.last_name || ""}`.trim();
}

function getAge(p: any): string {
  if (!p.birth_year) return "";
  const year = p.death_year || new Date().getFullYear();
  const age = year - p.birth_year;
  return `${age}y`;
}

const GEN_COLORS: Record<number, string> = {
  1: "border-amber-500/50 bg-amber-500/5",
  2: "border-sky-500/50 bg-sky-500/5",
  3: "border-emerald-500/50 bg-emerald-500/5",
  4: "border-violet-500/50 bg-violet-500/5",
  5: "border-rose-500/50 bg-rose-500/5",
};

export default function MobileFamilyTree() {
  const {
    persons,
    viewerId,
    relationshipLabelMap,
    expandedGenerations,
    toggleGeneration,
    expandAllGenerations,
    collapseAllGenerations,
    setSelectedPersonId,
  } = useFamilyTreeStore();
  const [search, setSearch] = useState("");
  const [compact, setCompact] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const generations = useMemo(() => {
    const map = new Map<number, typeof persons>();
    persons.forEach((p) => {
      const gen = p.generation_level ?? 0;
      if (!map.has(gen)) map.set(gen, []);
      map.get(gen)!.push(p);
    });
    return Array.from(map.entries()).sort(([a], [b]) => a - b);
  }, [persons]);

  const filteredGenerations = useMemo(() => {
    if (!search) return generations;
    return generations
      .map(([level, members]) => {
        const filtered = members.filter(
          (p) => getFullName(p).toLowerCase().includes(search.toLowerCase())
        );
        return [level, filtered] as [number, typeof persons];
      })
      .filter(([, members]) => members.length > 0);
  }, [generations, search]);

  const viewer = persons.find((p) => p.id === viewerId);
  const selected = selectedId ? persons.find((p) => p.id === selectedId) : null;
  const viewerGen = viewer?.generation_level ?? 3;

  return (
    <div className="max-w-2xl mx-auto px-3 py-4">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <Link href="/" className="text-xs text-text-secondary hover:text-text">&larr; Dashboard</Link>
          <h1 className="text-lg font-bold font-display text-text">Family Tree</h1>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => setCompact(!compact)}
            className="text-[10px] px-2 py-1 rounded bg-bg-card border border-border text-text-muted">
            {compact ? "Detailed" : "Compact"}
          </button>
          <button onClick={expandAllGenerations} className="text-[10px] px-2 py-1 rounded bg-bg-card border border-border text-text-muted">
            Expand All
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="mb-4">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search family members..."
          className="w-full bg-bg-card text-text rounded-xl px-4 py-2.5 border border-border text-sm focus:outline-none focus:border-primary"
        />
      </div>

      {/* Compact generation view */}
      <div className="space-y-4">
        {filteredGenerations.map(([level, members]) => {
          const isExpanded = expandedGenerations.has(level);
          const isViewerGen = level === viewerGen;
          const relToViewer = level < viewerGen ? "ancestors" : level > viewerGen ? "descendants" : "your generation";
          return (
            <div key={level} className={`rounded-xl border ${GEN_COLORS[level] || "border-slate-700/50 bg-slate-800/30"}`}>
              <button
                onClick={() => toggleGeneration(level)}
                className="w-full flex items-center justify-between px-4 py-2.5"
              >
                <div className="flex items-center gap-2">
                  <span className={`text-xs font-bold ${isViewerGen ? "text-primary" : "text-text-muted"} uppercase tracking-wider`}>
                    {level === 1 ? "Great Grandparents" : level === 2 ? "Grandparents" : level === 3 ? "Parents" : level === 4 ? "Your Generation" : level === 5 ? "Children" : `Generation ${level}`}
                  </span>
                  <span className="text-[10px] text-text-muted">({members.length})</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[9px] text-text-muted">{relToViewer}</span>
                  <span className="text-text-muted text-sm">{isExpanded ? "−" : "+"}</span>
                </div>
              </button>

              {isExpanded && (
                <div className="px-3 pb-3 space-y-1.5">
                  {members.map((p) => {
                    const relLabel = p.id === viewerId ? "You" : (relationshipLabelMap[p.id] || "");
                    const relColor = getRelationshipColor(relLabel);
                    const isSelected = selectedId === p.id;
                    return (
                      <button
                        key={p.id}
                        onClick={() => setSelectedId(isSelected ? null : p.id)}
                        className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                          isSelected
                            ? "bg-primary/10 border border-primary/30"
                            : "bg-bg border border-border hover:bg-border/50"
                        }`}
                      >
                        {/* Avatar */}
                        <div className="w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold text-white shrink-0 overflow-hidden"
                          style={{ backgroundColor: relLabel ? relColor : (p.gender === "male" ? "#3B82F6" : "#EC4899") }}>
                          {p.photo_url ? (
                            <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
                          ) : (p.first_name[0] + (p.last_name?.[0] ?? "")).toUpperCase()}
                        </div>
                        {/* Info */}
                        <div className="flex-1 min-w-0 text-left">
                          <div className="flex items-center gap-2">
                            <span className={`text-sm font-bold truncate ${p.id === viewerId ? "text-primary" : "text-text"}`}>
                              {getFullName(p)}
                            </span>
                            {getAge(p) && <span className="text-[10px] text-text-muted">{getAge(p)}</span>}
                          </div>
                          {relLabel && (
                            <span className="text-[10px] font-medium" style={{ color: relColor }}>{relLabel}</span>
                          )}
                        </div>
                        {/* Living indicator */}
                        <div className={`w-2 h-2 rounded-full ${p.living_status ? "bg-green-500" : "bg-slate-600"}`} />
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Selected member detail */}
      {selected && (
        <div className="fixed inset-0 z-50 bg-black/60 flex items-end sm:items-center justify-center p-4"
          onClick={() => setSelectedId(null)}>
          <div className="bg-bg-card rounded-2xl w-full max-w-sm p-6 border border-border shadow-xl"
            onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center gap-4 mb-4">
              <div className="w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold text-white shrink-0 overflow-hidden"
                style={{ backgroundColor: relationshipLabelMap[selected.id] ? getRelationshipColor(relationshipLabelMap[selected.id]) : (selected.gender === "male" ? "#3B82F6" : "#EC4899") }}>
                {selected.photo_url ? (
                  <img src={selected.photo_url} alt="" className="w-full h-full object-cover" />
                ) : (selected.first_name[0] + (selected.last_name?.[0] ?? "")).toUpperCase()}
              </div>
              <div>
                <h2 className="font-bold font-display text-text text-lg">{getFullName(selected)}</h2>
                <p className="text-sm text-primary">{relationshipLabelMap[selected.id] || "Family Member"}</p>
              </div>
            </div>
            <div className="space-y-2 text-sm text-text-secondary">
              {selected.living_status !== undefined && (
                <p>Status: <span className={selected.living_status ? "text-green-500" : "text-slate-500"}>{selected.living_status ? "Living" : "Deceased"}</span></p>
              )}
              {selected.gender && <p>Gender: <span className="capitalize">{selected.gender}</span></p>}
              {selected.birth_year && <p>Born: {selected.birth_year}</p>}
              {selected.death_year && <p>Died: {selected.death_year}</p>}
              {selected.native_village && <p>Village: {selected.native_village}</p>}
              {selected.biography && <p className="italic mt-2">{selected.biography}</p>}
            </div>
            <div className="flex gap-2 mt-4">
              <Link href={`/family/members`} className="flex-1 text-center text-sm py-2 rounded-lg bg-primary text-white font-bold">
                View Profile
              </Link>
              <button onClick={() => setSelectedId(null)} className="px-4 py-2 text-sm rounded-lg border border-border text-text-secondary">
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
