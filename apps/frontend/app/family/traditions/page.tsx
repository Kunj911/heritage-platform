"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyTradition } from "../../../types";

const CATEGORIES = ["all", "festival", "ritual", "celebration", "custom", "ceremony"];

export default function FamilyTraditions() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [filter, setFilter] = useState("all");
  const [traditions, setTraditions] = useState<FamilyTradition[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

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
    const category = filter === "all" ? undefined : filter;
    familyService.getTraditions(activeFamilyId, category)
      .then(setTraditions)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, filter]);

  if (loading) {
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

  const displayName = (t: FamilyTradition) => t.title || t.name;

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <h1 className="text-3xl font-bold font-display text-text">Family Traditions</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Festivals, rituals, and customs of the ${families[0].name}` : "Family traditions"}
          </p>
        </div>

        <div className="flex gap-2 mb-8 flex-wrap">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => setFilter(cat)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                filter === cat
                  ? "bg-primary text-white"
                  : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {traditions.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No traditions found.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {traditions.map((tradition) => (
              <div key={tradition.id} className="rounded-xl bg-bg-card border border-border p-6 hover:shadow-md transition-all group">
                <div className="flex items-start justify-between mb-3">
                  <span className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                    {tradition.category}
                  </span>
                  {tradition.frequency && (
                    <span className="text-xs text-text-muted">{tradition.frequency}</span>
                  )}
                </div>
                <h3 className="text-lg font-bold font-display text-text mb-2">{displayName(tradition)}</h3>
                {tradition.description && (
                  <p className="text-sm text-text-secondary leading-relaxed mb-4">{tradition.description}</p>
                )}
                {tradition.origin_story && (
                  <div className="pt-3 border-t border-border">
                    <p className="text-xs text-text-muted font-medium mb-1">Origin Story</p>
                    <p className="text-sm text-text-secondary italic leading-relaxed">&ldquo;{tradition.origin_story}&rdquo;</p>
                  </div>
                )}
                {tradition.associated_members && tradition.associated_members.length > 0 && (
                  <div className="pt-3 border-t border-border mt-3">
                    <p className="text-xs text-text-muted font-medium mb-1">Associated Members</p>
                    <div className="flex flex-wrap gap-1.5">
                      {tradition.associated_members.map((m: any, i: number) => (
                        <span key={i} className="px-2 py-0.5 rounded-full bg-bg-muted text-text-secondary text-xs">
                          {typeof m === "string" ? m : m.name || m.first_name || ""}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
