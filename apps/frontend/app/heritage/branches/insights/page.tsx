"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { Family, BranchInsights } from "../../../../types";

export default function BranchInsightsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [insights, setInsights] = useState<BranchInsights | null>(null);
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
    familyService.getBranchInsights(activeFamilyId)
      .then(setInsights)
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
        <Link href="/heritage/branches" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Branches</Link>
        <h1 className="text-3xl font-bold font-display text-text mb-2">Branch Insights</h1>
        <p className="text-text-secondary mb-8">Understanding how your family branches grow, preserve, and thrive</p>

        {insights && (
          <>
            <div className="mb-8 text-center">
              <div className="text-5xl text-primary font-bold font-display">{insights.total_branches}</div>
              <div className="text-sm text-text-muted mt-1">Total Branches</div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {insights.largest_branch && (
                <InsightCard
                  title="Largest Branch"
                  icon="👥"
                  branch={insights.largest_branch}
                  detail={`${insights.largest_branch.member_count} members`}
                />
              )}
              {insights.oldest_branch && (
                <InsightCard
                  title="Oldest Branch"
                  icon="📅"
                  branch={insights.oldest_branch}
                  detail={insights.oldest_branch.founding_date || "Earliest established"}
                />
              )}
              {insights.most_active_branch && (
                <InsightCard
                  title="Most Active Branch"
                  icon="⚡"
                  branch={insights.most_active_branch}
                  detail={`${insights.most_active_branch.total_score || "N/A"} heritage score`}
                />
              )}
              {insights.most_preserved_branch && (
                <InsightCard
                  title="Most Preserved Branch"
                  icon="🏛"
                  branch={insights.most_preserved_branch}
                  detail="Highest heritage preservation"
                />
              )}
              {insights.most_documented_branch && (
                <InsightCard
                  title="Most Documented Branch"
                  icon="📚"
                  branch={insights.most_documented_branch}
                  detail="Most archives & documents"
                />
              )}
            </div>

            <div className="mt-8 p-6 rounded-xl border border-border bg-bg-card">
              <h2 className="font-bold font-display text-text mb-3">About These Insights</h2>
              <p className="text-sm text-text-secondary">
                These insights are informational, not competitive. They help you understand how
                different branches contribute to your family&apos;s heritage. Each branch has its own
                unique story, and the heritage score reflects the preservation of that story
                through content, archives, events, and traditions.
              </p>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function InsightCard({ title, icon, branch, detail }: {
  title: string; icon: string; branch: any; detail: string;
}) {
  return (
    <Link
      href={`/heritage/branches/${branch.id}`}
      className="rounded-xl border border-border bg-bg-card p-6 hover:shadow-md transition-all group"
    >
      <div className="flex items-center gap-3 mb-3">
        <span className="text-2xl">{icon}</span>
        <h3 className="font-bold font-display text-text group-hover:text-primary transition-colors">{title}</h3>
      </div>
      <div className="flex items-center gap-3 mb-2">
        <div className="w-10 h-10 rounded-full bg-primary/10 text-primary flex items-center justify-center text-lg font-bold">
          {branch.branch_name?.charAt(0) || "?"}
        </div>
        <div>
          <p className="font-medium text-text">{branch.branch_name}</p>
          <p className="text-xs text-text-muted">{detail}</p>
        </div>
      </div>
      {branch.description && (
        <p className="text-xs text-text-secondary line-clamp-2 mt-2">{branch.description}</p>
      )}
    </Link>
  );
}
