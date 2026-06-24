"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useParams } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { Family, LifeJourney } from "../../../../types";

const TYPE_ICONS: Record<string, string> = {
  birth: "✨", death: "🕊", marriage: "💍", migration: "🧭",
  business: "🏢", achievement: "🏆", story: "📖", recipe: "🍳",
  tradition: "🎭", education: "📚", graduation: "🎓", retirement: "🌅",
  family_event: "📅", custom: "📌",
};

export default function LifeJourneyPage() {
  const router = useRouter();
  const params = useParams();
  const memberId = params?.memberId as string;
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [journey, setJourney] = useState<LifeJourney | null>(null);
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
    if (!activeFamilyId || !memberId) return;
    setLoading(true);
    familyService.getLifeJourney(activeFamilyId, memberId)
      .then(setJourney)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, memberId]);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-48 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  const entries = journey?.entries || [];

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/family/members" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Members</Link>
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 rounded-full bg-primary/10 text-primary flex items-center justify-center text-3xl">
              {TYPE_ICONS.birth}
            </div>
            <div>
              <h1 className="text-3xl font-bold font-display text-text">{journey?.member_name || "Member"}</h1>
              <p className="text-text-secondary mt-1">Life Journey Timeline</p>
            </div>
          </div>
        </div>

        {entries.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">🌱</div>
            <p className="text-text-muted text-sm">No life journey events found for this member.</p>
          </div>
        ) : (
          <div className="relative">
            <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-gradient-to-b from-primary/30 via-primary/10 to-transparent" />
            <div className="space-y-8">
              {entries.map((entry) => (
                <div key={`${entry.source}-${entry.id}`} className="relative pl-16">
                  <div className="absolute left-4 top-1 w-8 h-8 rounded-full bg-bg-card border-2 border-primary/30 flex items-center justify-center text-sm shadow-sm">
                    {TYPE_ICONS[entry.event_type] || "📌"}
                  </div>
                  <div className="rounded-xl bg-bg-card border border-border p-5 hover:shadow-md transition-all">
                    <div className="flex items-center gap-2 mb-2">
                      {entry.event_year && (
                        <span className="text-sm font-bold font-display text-primary">{entry.event_year}</span>
                      )}
                      <span className="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                        {entry.event_type.replace("_", " ")}
                      </span>
                    </div>
                    <h3 className="text-lg font-bold font-display text-text">{entry.title}</h3>
                    {entry.description && (
                      <p className="text-sm text-text-secondary mt-2 leading-relaxed">{entry.description}</p>
                    )}
                    {entry.created_by_relationship && (
                      <p className="text-xs text-primary mt-2 font-medium">
                        Related to you as {entry.created_by_relationship}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
