"use client";

import { useEffect, useState, useMemo } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { useFamilyTreeStore } from "../../../stores/family-tree";
import { familyTreeService } from "../../../services/family-tree";
import { familyService } from "../../../services/family";
import { getRelationshipColor, RELATIONSHIP_CATEGORIES } from "../tree/utils/constants";
import { PersonForm } from "../../../components/members/PersonForm";
import { Button } from "../../../components/ui/Button";
import type { Family } from "../../../types";
function getFullName(p: { first_name: string; middle_name?: string | null; last_name?: string | null }) {
  return `${p.first_name}${p.middle_name ? " " + p.middle_name : ""} ${p.last_name || ""}`.trim();
}
type FilterKey = "all" | "male" | "female" | "gen1" | "gen2" | "gen3" | "gen4" | "living" | "deceased";
type RelationshipCategoryKey = string | null;

export default function FamilyMembers() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { persons, fetchTree, isLoading, error, relationshipLabelMap, viewerId, inferredRelationships } = useFamilyTreeStore();
  const [filter, setFilter] = useState<FilterKey>("all");
  const [relCategory, setRelCategory] = useState<RelationshipCategoryKey>(null);
  const [search, setSearch] = useState("");
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [loadingFamily, setLoadingFamily] = useState(true);
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [showAddModal, setShowAddModal] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    setLoadingFamily(true);
    familyService.getFamilies()
      .then((fams) => {
        setFamilies(fams);
        if (fams.length > 0) {
          setActiveFamilyId(fams[0].id);
        }
      })
      .catch(() => {})
      .finally(() => setLoadingFamily(false));
  }, []);

  useEffect(() => {
    if (activeFamilyId) {
      fetchTree(activeFamilyId).catch(() => {});
    }
  }, [activeFamilyId, fetchTree]);

  const filtered = useMemo(() => {
    let list = persons;
    if (filter === "male" || filter === "female") list = list.filter((p) => p.gender === filter);
    if (filter === "gen1") list = list.filter((p) => p.generation_level === 1);
    if (filter === "gen2") list = list.filter((p) => p.generation_level === 2);
    if (filter === "gen3") list = list.filter((p) => p.generation_level === 3);
    if (filter === "gen4") list = list.filter((p) => p.generation_level === 4);
    if (filter === "living") list = list.filter((p) => p.living_status);
    if (filter === "deceased") list = list.filter((p) => !p.living_status);
    if (relCategory) {
      const cat = RELATIONSHIP_CATEGORIES.find((c) => c.name === relCategory);
      if (cat) {
        list = list.filter((p) => {
          if (p.id === viewerId) return false;
          const rel = inferredRelationships.find((r) => r.person_id === p.id);
          return rel && cat.types.includes(rel.relationship_type) ? true : false;
        });
      }
    }
    if (search) list = list.filter((p) => getFullName(p).toLowerCase().includes(search.toLowerCase()));
    return list;
  }, [persons, filter, relCategory, viewerId, inferredRelationships, search]);

  const handleAddPerson = async (data: any) => {
    if (!activeFamilyId) return;
    setActionError(null);
    try {
      await familyTreeService.createPerson(activeFamilyId, {
        first_name: data.first_name,
        middle_name: data.middle_name || null,
        last_name: data.last_name || null,
        nickname: data.nickname || null,
        gender: data.gender,
        date_of_birth: data.date_of_birth || null,
        date_of_death: data.date_of_death || null,
        living_status: data.living_status,
        birth_year: data.birth_year ? parseInt(data.birth_year) : null,
        death_year: data.death_year ? parseInt(data.death_year) : null,
        birth_place: data.birth_place || null,
        death_place: data.death_place || null,
        native_village: data.native_village || null,
        photo_url: data.photo_url || null,
        biography: data.biography || null,
      });
      await fetchTree(activeFamilyId);
      setShowAddModal(false);
    } catch (err: any) {
      setActionError(err.message || "Failed to add person");
    }
  };

  const filters: { key: FilterKey; label: string }[] = [
    { key: "all", label: "All" },
    { key: "male", label: "Male" },
    { key: "female", label: "Female" },
    { key: "gen1", label: "Gen 1" },
    { key: "gen2", label: "Gen 2" },
    { key: "gen3", label: "Gen 3" },
    { key: "gen4", label: "Gen 4" },
    { key: "living", label: "Living" },
    { key: "deceased", label: "Deceased" },
  ];

  if (loadingFamily) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  if (families.length === 0) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <h1 className="text-3xl font-bold font-display text-text">Family Members</h1>
          <p className="text-red-400 mt-2">No family found. Please set up your family data first.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-8">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold font-display text-text">Family Members</h1>
              {isLoading ? (
                <p className="text-text-secondary mt-1">Loading members...</p>
              ) : error ? (
                <p className="text-red-400 mt-1">Could not load members. <button onClick={() => activeFamilyId && fetchTree(activeFamilyId)} className="underline">Retry</button></p>
              ) : (
                <p className="text-text-secondary mt-1">{persons.length} members</p>
              )}
            </div>
            <Button variant="primary" size="sm" onClick={() => setShowAddModal(true)}>+ Add Person</Button>
          </div>
          {actionError && <p className="text-xs text-red-500 mt-2">{actionError}</p>}
        </div>

        {/* Basic Filters */}
        <div className="flex flex-wrap items-center gap-2 mb-3">
          {filters.map((f) => (
            <button key={f.key} onClick={() => setFilter(f.key)}
              className={`text-xs px-3 py-1.5 rounded-full transition-colors ${filter === f.key ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border hover:bg-border"}`}>
              {f.label}
            </button>
          ))}
          <div className="flex items-center gap-2 ml-auto">
            <button onClick={() => setViewMode("grid")} className={`p-1.5 rounded ${viewMode === "grid" ? "bg-primary/10 text-primary" : "text-text-muted"}`} title="Grid view">⊞</button>
            <button onClick={() => setViewMode("list")} className={`p-1.5 rounded ${viewMode === "list" ? "bg-primary/10 text-primary" : "text-text-muted"}`} title="List view">≡</button>
            <input type="text" placeholder="Search..." value={search} onChange={(e) => setSearch(e.target.value)}
              className="bg-bg-card text-text text-xs px-3 py-1.5 rounded-lg border border-border w-32 sm:w-40 focus:outline-none focus:border-primary" />
          </div>
        </div>

        {/* Relationship Category Filters */}
        <div className="flex flex-wrap items-center gap-2 mb-6">
          <button onClick={() => setRelCategory(null)}
            className={`text-xs px-3 py-1.5 rounded-full transition-colors ${relCategory === null ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border hover:bg-border"}`}>
            All Relations
          </button>
          {RELATIONSHIP_CATEGORIES
            .filter((cat) => cat.types.length > 0)
            .map((cat) => {
              const count = persons.filter((p) => {
                if (p.id === viewerId) return false;
                const rel = inferredRelationships.find((r) => r.person_id === p.id);
                return rel ? cat.types.includes(rel.relationship_type) : false;
              }).length;
              return (
                <button key={cat.name} onClick={() => setRelCategory(cat.name)}
                  className={`text-xs px-3 py-1.5 rounded-full transition-colors ${relCategory === cat.name ? "bg-primary text-white" : "bg-bg-card text-text-secondary border border-border hover:bg-border"}`}>
                  {cat.label} ({count})
                </button>
              );
            })}
        </div>

        {/* Stats bar */}
        <div className="flex flex-wrap gap-4 mb-6 text-xs text-text-secondary">
          <span>♂ {persons.filter((p) => p.gender === "male").length} men</span>
          <span>♀ {persons.filter((p) => p.gender === "female").length} women</span>
          <span>🟢 {persons.filter((p) => p.living_status).length} living</span>
          <span>⚫ {persons.filter((p) => !p.living_status).length} deceased</span>
          <span className="text-primary">{filtered.length} shown</span>
        </div>

        {/* Members */}
        {viewMode === "grid" ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {filtered.map((p) => {
            const relLabel = p.id === viewerId ? "You" : (relationshipLabelMap[p.id] || "");
            const relColor = getRelationshipColor(relLabel);
            return (
            <Link key={p.id} href={`/family/members/${p.id}`} className="rounded-xl bg-bg-card border border-border p-5 hover:shadow-md transition-all block">
              <div className="flex items-start gap-3">
                <div className="w-11 h-11 rounded-full flex items-center justify-center text-sm font-bold text-white shrink-0 overflow-hidden"
                  style={{ backgroundColor: relLabel ? relColor : (p.gender === "male" ? "#3B82F6" : "#EC4899") }}>
                  {p.photo_url ? (
                    <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
                  ) : (p.first_name[0] + (p.last_name?.[0] ?? "")).toUpperCase()}
                </div>
                <div className="space-y-0.5 min-w-0 flex-1">
                  <h3 className="text-sm font-bold font-display text-text truncate">{getFullName(p)}</h3>
                  {p.nickname && (
                    <p className="text-[10px] italic text-text-muted">&ldquo;{p.nickname}&rdquo;</p>
                  )}
                  <div className="flex items-center gap-1.5 flex-wrap">
                    {relLabel && (
                      <span className="px-1.5 py-0.5 rounded text-[10px] font-semibold"
                        style={{ backgroundColor: `${relColor}22`, color: relColor }}>
                        {relLabel}
                      </span>
                    )}
                    {p.generation_level !== null && p.generation_level !== undefined && (
                      <span className={`px-1.5 py-0.5 rounded text-[10px] font-medium ${
                        p.generation_level === 1 ? "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400" :
                        p.generation_level === 2 ? "bg-sky-100 text-sky-700 dark:bg-sky-900/30 dark:text-sky-400" :
                        p.generation_level === 3 ? "bg-primary/10 text-primary" :
                        "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400"
                      }`}>Gen {p.generation_level}</span>
                    )}
                    <span className="text-[10px] text-text-muted capitalize">{p.gender}</span>
                    <span className={`text-[10px] ${p.living_status ? "text-green-500" : "text-slate-500"}`}>
                      {p.living_status ? "Living" : "Deceased"}
                    </span>
                    {p.native_village && (
                      <span className="text-[10px] text-text-muted">&middot; {p.native_village}</span>
                    )}
                  </div>
                  </div>
                </div>

              {p.biography && (
                <p className="text-xs text-text-secondary leading-relaxed mt-2">{p.biography}</p>
              )}
            </Link>
            );
          })}
        </div>
        ) : (
        <div className="space-y-1.5">
          {filtered.map((p) => {
            const relLabel = p.id === viewerId ? "You" : (relationshipLabelMap[p.id] || "");
            const relColor = getRelationshipColor(relLabel);
            return (
              <Link key={p.id} href={`/family/members/${p.id}`} className="flex items-center gap-3 px-4 py-3 rounded-lg bg-bg-card border border-border hover:bg-border/50 transition-colors">
                <div className="w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0 overflow-hidden"
                  style={{ backgroundColor: relLabel ? relColor : (p.gender === "male" ? "#3B82F6" : "#EC4899") }}>
                  {p.photo_url ? (
                    <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
                  ) : (p.first_name[0] + (p.last_name?.[0] ?? "")).toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold text-text truncate">{getFullName(p)}</span>
                    <span className={`w-1.5 h-1.5 rounded-full ${p.living_status ? "bg-green-500" : "bg-slate-500"}`} />
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-medium" style={{ color: relColor }}>{relLabel || "Family Member"}</span>
                    <span className="text-[9px] text-text-muted capitalize">{p.gender}</span>
                    {p.branch_name && <span className="text-[9px] text-primary">{p.branch_name}</span>}
                  </div>
                </div>
                <span className="text-[10px] text-primary">&rarr;</span>
              </Link>
            );
          })}
        </div>
        )}

        {filtered.length === 0 && (
          <div className="text-center py-12 text-text-muted text-sm">No members match the current filter.</div>
        )}
      </div>

      <PersonForm
        isOpen={showAddModal}
        onClose={() => setShowAddModal(false)}
        onSubmit={handleAddPerson}
        title="Add Family Member"
      />
    </div>
  );
}
