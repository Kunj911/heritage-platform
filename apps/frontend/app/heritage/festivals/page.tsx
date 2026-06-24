"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyFestival } from "../../../types";

export default function FestivalsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [festivals, setFestivals] = useState<FamilyFestival[]>([]);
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
    familyService.getFestivals(activeFamilyId)
      .then(setFestivals)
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
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {[1, 2, 3].map((i) => <div key={i} className="h-48 bg-charcoal/10 rounded-xl" />)}
            </div>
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
          <h1 className="text-3xl font-bold font-display text-text">Family Festivals</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Festivals celebrated by the ${families[0].name}` : "Family festivals"}
          </p>
        </div>

        {festivals.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No festivals found. Festivals will appear here once added.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {festivals.map((festival) => (
              <div key={festival.id} className="rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all group">
                {festival.photos && festival.photos.length > 0 && (
                  <div className="aspect-video bg-bg-muted overflow-hidden">
                    <img src={festival.photos[0]} alt={festival.festival_name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                  </div>
                )}
                <div className="p-6">
                  <h3 className="text-lg font-bold font-display text-text mb-2">{festival.festival_name}</h3>
                  {festival.description && (
                    <p className="text-sm text-text-secondary leading-relaxed mb-4">{festival.description}</p>
                  )}
                  {festival.family_significance && (
                    <div className="pt-3 border-t border-border">
                      <p className="text-xs text-text-muted font-medium mb-1">Significance</p>
                      <p className="text-sm text-text-secondary italic">{festival.family_significance}</p>
                    </div>
                  )}
                  {festival.rituals && festival.rituals.length > 0 && (
                    <div className="pt-3 border-t border-border mt-3">
                      <p className="text-xs text-text-muted font-medium mb-1">Rituals ({festival.rituals.length})</p>
                      <div className="flex flex-wrap gap-1.5">
                        {festival.rituals.slice(0, 3).map((r, i) => (
                          <span key={i} className="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-xs">{r}</span>
                        ))}
                        {festival.rituals.length > 3 && (
                          <span className="px-2 py-0.5 rounded-full bg-bg-muted text-text-muted text-xs">+{festival.rituals.length - 3}</span>
                        )}
                      </div>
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
