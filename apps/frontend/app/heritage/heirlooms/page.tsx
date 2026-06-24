"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyHeirloom } from "../../../types";

export default function HeirloomsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [heirlooms, setHeirlooms] = useState<FamilyHeirloom[]>([]);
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
    familyService.getHeirlooms(activeFamilyId)
      .then(setHeirlooms)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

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
          <h1 className="text-3xl font-bold font-display text-text">Family Heirlooms</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Treasured possessions of the ${families[0].name}` : "Family heirlooms"}
          </p>
        </div>

        {heirlooms.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No heirlooms found.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {heirlooms.map((heirloom) => (
              <div key={heirloom.id} className="rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all group">
                {heirloom.media && heirloom.media.length > 0 && (
                  <div className="aspect-[4/3] bg-bg-muted overflow-hidden">
                    <img src={heirloom.media[0]} alt={heirloom.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                  </div>
                )}
                <div className="p-6">
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="text-lg font-bold font-display text-text">{heirloom.name}</h3>
                    {heirloom.origin_date && (
                      <span className="text-xs text-text-muted whitespace-nowrap ml-2">{heirloom.origin_date}</span>
                    )}
                  </div>
                  {heirloom.description && (
                    <p className="text-sm text-text-secondary leading-relaxed mb-4">{heirloom.description}</p>
                  )}
                  <div className="space-y-2 text-sm">
                    {heirloom.current_owner && (
                      <div className="flex items-center gap-2">
                        <span className="text-text-muted text-xs font-medium uppercase tracking-wider">Current Owner</span>
                        <span className="text-text-secondary">{heirloom.current_owner}</span>
                      </div>
                    )}
                    {heirloom.historical_owner && (
                      <div className="flex items-center gap-2">
                        <span className="text-text-muted text-xs font-medium uppercase tracking-wider">Historical Owner</span>
                        <span className="text-text-secondary">{heirloom.historical_owner}</span>
                      </div>
                    )}
                    {heirloom.location && (
                      <div className="flex items-center gap-2">
                        <span className="text-text-muted text-xs font-medium uppercase tracking-wider">Location</span>
                        <span className="text-text-secondary">{heirloom.location}</span>
                      </div>
                    )}
                  </div>
                  {heirloom.story && (
                    <div className="pt-3 mt-3 border-t border-border">
                      <p className="text-xs text-text-muted font-medium mb-1">Story</p>
                      <p className="text-sm text-text-secondary italic leading-relaxed">&ldquo;{heirloom.story}&rdquo;</p>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
