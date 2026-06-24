"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyMigration } from "../../../types";

export default function FamilyMigrations() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [migrations, setMigrations] = useState<FamilyMigration[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies()
      .then((fams) => {
        setFamilies(fams);
        if (fams.length > 0) setActiveFamilyId(fams[0].id);
      })
      .catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!activeFamilyId) return;
    setLoading(true);
    familyService.getMigrations(activeFamilyId)
      .then(setMigrations)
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
          <h1 className="text-3xl font-bold font-display text-text">Family Migrations</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name
              ? `The journey of the ${families[0].name} across regions`
              : "Family migrations"}
          </p>
        </div>

        {migrations.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No migrations recorded.</div>
        ) : (
          <div className="max-w-4xl mx-auto">
            <div className="relative">
              <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-border" />

              {migrations.map((migration) => (
                <div key={migration.id} className="relative pl-20 pb-12 last:pb-0">
                  <div className="absolute left-5 top-1 w-6 h-6 rounded-full bg-primary border-4 border-bg-card flex items-center justify-center">
                    <div className="w-2 h-2 rounded-full bg-white" />
                  </div>

                  <div className="rounded-xl bg-bg-card border border-border p-6 hover:shadow-md transition-all">
                    {migration.year && (
                      <div className="flex items-start justify-between mb-3">
                        <span className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium">
                          {migration.year}
                        </span>
                      </div>
                    )}

                    <div className="flex items-center gap-3 mb-3">
                      <span className="text-sm font-medium text-text">{migration.from_location}</span>
                      <svg className="h-4 w-4 text-primary shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                      </svg>
                      <span className="text-sm font-medium text-text">{migration.to_location}</span>
                    </div>

                    {migration.reason && (
                      <>
                        <p className="text-xs text-text-muted font-medium mb-2">Reason</p>
                        <p className="text-sm text-text-secondary mb-3">{migration.reason}</p>
                      </>
                    )}

                    {migration.story && (
                      <div className="p-4 rounded-lg bg-bg-muted/50 border border-border">
                        <p className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-1">Story</p>
                        <p className="text-sm text-text-secondary leading-relaxed italic">
                          &ldquo;{migration.story}&rdquo;
                        </p>
                      </div>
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
