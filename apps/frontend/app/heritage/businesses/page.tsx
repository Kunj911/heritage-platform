"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyBusiness } from "../../../types";

export default function BusinessesPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [businesses, setBusinesses] = useState<FamilyBusiness[]>([]);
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
    familyService.getBusinesses(activeFamilyId)
      .then(setBusinesses)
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
          <h1 className="text-3xl font-bold font-display text-text">Family Businesses</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Businesses founded by the ${families[0].name}` : "Family businesses"}
          </p>
        </div>

        {businesses.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No businesses found.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {businesses.map((biz) => (
              <div key={biz.id} className="rounded-xl bg-bg-card border border-border overflow-hidden hover:shadow-md transition-all group">
                {biz.photos && biz.photos.length > 0 && (
                  <div className="aspect-video bg-bg-muted overflow-hidden">
                    <img src={biz.photos[0]} alt={biz.business_name} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                  </div>
                )}
                <div className="p-6">
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="text-lg font-bold font-display text-text">{biz.business_name}</h3>
                    {biz.founded_date && (
                      <span className="text-xs text-text-muted whitespace-nowrap ml-2">{biz.founded_date}</span>
                    )}
                  </div>
                  {biz.industry && (
                    <span className="inline-block px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium mb-3">
                      {biz.industry}
                    </span>
                  )}
                  {biz.history && (
                    <p className="text-sm text-text-secondary leading-relaxed mb-4">{biz.history}</p>
                  )}
                  <div className="space-y-1.5 text-sm">
                    {biz.founder && (
                      <div className="flex items-center gap-2">
                        <span className="text-text-muted text-xs font-medium uppercase tracking-wider">Founder</span>
                        <span className="text-text-secondary">{biz.founder}</span>
                      </div>
                    )}
                    {biz.achievements && biz.achievements.length > 0 && (
                      <div className="pt-2">
                        <span className="text-text-muted text-xs font-medium uppercase tracking-wider block mb-1">Achievements</span>
                        <ul className="space-y-1">
                          {biz.achievements.map((a, i) => (
                            <li key={i} className="text-sm text-text-secondary flex items-start gap-2">
                              <span className="text-primary mt-0.5">&#x2022;</span>
                              {a}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
