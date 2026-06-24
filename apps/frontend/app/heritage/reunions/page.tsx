"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyEventExtended } from "../../../types";

const STATUS_STYLES: Record<string, string> = {
  planned: "bg-blue-100 text-blue-700",
  ongoing: "bg-green-100 text-green-700",
  completed: "bg-gray-100 text-gray-500",
  cancelled: "bg-red-100 text-red-600",
};

export default function ReunionsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [reunions, setReunions] = useState<FamilyEventExtended[]>([]);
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
    familyService.getReunions(activeFamilyId)
      .then(setReunions)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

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

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
            <h1 className="text-3xl font-bold font-display text-text">Family Reunions</h1>
            <p className="text-text-secondary mt-1">{reunions.length} reunions planned</p>
          </div>
          <Link href="/heritage/events/new"
            className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 text-sm font-medium">
            + Plan Reunion
          </Link>
        </div>

        {reunions.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">🤝</div>
            <p className="text-text-muted text-sm">No family reunions yet. Plan your first reunion!</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {reunions.map((r) => (
              <Link key={r.id} href={`/heritage/events/${r.id}`}
                className="rounded-xl border border-border bg-bg-card hover:shadow-md transition-all overflow-hidden group">
                {r.cover_image && (
                  <div className="h-32 bg-charcoal/5 overflow-hidden">
                    <img src={r.cover_image} alt="" className="w-full h-full object-cover group-hover:scale-105 transition-transform" />
                  </div>
                )}
                <div className="p-5">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[r.status] || ""}`}>{r.status}</span>
                  <h3 className="text-lg font-bold font-display text-text mt-2 group-hover:text-primary transition-colors">{r.title}</h3>
                  {r.description && <p className="text-sm text-text-secondary mt-1 line-clamp-2">{r.description}</p>}
                  <div className="flex items-center gap-3 mt-3 text-xs text-text-muted">
                    {r.event_year && <span>{r.event_year}</span>}
                    {r.location && <span>{r.location}</span>}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
