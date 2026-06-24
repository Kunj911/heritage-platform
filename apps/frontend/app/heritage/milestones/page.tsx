"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyMilestone } from "../../../types";

const MILESTONE_ICONS: Record<string, string> = {
  first_graduate: "🎓", first_business: "🏢", first_migration_abroad: "✈️",
  hundredth_member: "👨‍👩‍👧‍👦", major_achievement: "🏆", anniversary: "🎊",
  reunion: "🤝", property: "🏠", birth: "✨", marriage: "💍",
  custom: "⭐",
};

export default function MilestonesPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [milestones, setMilestones] = useState<FamilyMilestone[]>([]);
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
    familyService.getMilestones(activeFamilyId)
      .then(setMilestones)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const sorted = [...milestones].sort((a, b) => (a.year || 9999) - (b.year || 9999));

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

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <h1 className="text-3xl font-bold font-display text-text">Family Milestones</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Key milestones in the ${families[0].name} journey` : "Family milestones"}
          </p>
        </div>

        {milestones.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">🏆</div>
            <p className="text-text-muted text-sm">No milestones recorded yet. Milestones highlight major family achievements.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {sorted.map((ms) => (
              <div
                key={ms.id}
                className={`rounded-xl border p-6 transition-all hover:shadow-md ${
                  ms.is_highlighted ? "border-primary/40 bg-primary/[0.02] ring-1 ring-primary/20" : "border-border bg-bg-card"
                }`}
              >
                <div className="flex items-center gap-3 mb-3">
                  <div className={`w-12 h-12 rounded-full flex items-center justify-center text-2xl ${
                    ms.is_highlighted ? "bg-primary/10" : "bg-bg-muted"
                  }`}>
                    {MILESTONE_ICONS[ms.milestone_type] || "⭐"}
                  </div>
                  <div>
                    <span className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                      {ms.milestone_type.replace(/_/g, " ")}
                    </span>
                    {ms.year && (
                      <p className="text-sm font-bold font-display text-text mt-1">{ms.year}</p>
                    )}
                  </div>
                </div>
                <h3 className="text-lg font-bold font-display text-text mb-2">{ms.title}</h3>
                {ms.description && (
                  <p className="text-sm text-text-secondary leading-relaxed">{ms.description}</p>
                )}
                {ms.linked_members && ms.linked_members.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-border">
                    <p className="text-xs text-text-muted font-medium mb-1">Associated Members</p>
                    <div className="flex flex-wrap gap-1.5">
                      {ms.linked_members.map((m: any, i: number) => (
                        <span key={i} className="px-2 py-0.5 rounded-full bg-bg-muted text-text-secondary text-xs">
                          {typeof m === "string" ? m : m.name || ""}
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
