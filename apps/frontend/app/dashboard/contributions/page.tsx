// apps/frontend/app/dashboard/contributions/page.tsx

"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { contributionService } from "@/services/contribution";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { Skeleton } from "@/components/ui/Skeletons";
import Link from "next/link";

export default function UserContributionsListPage() {
  const router = useRouter();
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [sortOrder, setSortOrder] = useState<"newest" | "oldest">("newest");

  const statuses = [
    { id: "all", label: "All Statuses" },
    { id: "draft", label: "Drafts" },
    { id: "submitted", label: "Under Review" },
    { id: "changes_requested", label: "Changes Requested" },
    { id: "published", label: "Published" }
  ];

  const { data: list, isLoading } = useQuery({
    queryKey: ["userContributionsList", statusFilter],
    queryFn: async () => {
      try {
        const params: Record<string, any> = {};
        if (statusFilter !== "all") params.status = statusFilter;
        return await contributionService.getContributions(params);
      } catch (err) {
        console.warn("Backend unavailable, loading mock user contributions.");
      }

      // Local mock submissions list
      const mocks = [
        {
          id: "1",
          title: "Gateway of India",
          summary: "Grand Indo-Saracenic arch in Mumbai.",
          status: "draft",
          heritage_type: "tangible",
          created_at: new Date(Date.now() - 100000).toISOString()
        },
        {
          id: "2",
          title: "Manipuri Santhara Folk Song",
          summary: "Traditional devotional vocal songs representing local stories.",
          status: "submitted",
          heritage_type: "intangible",
          created_at: new Date(Date.now() - 2000000).toISOString()
        },
        {
          id: "3",
          title: "Ajanta Cave Paintings",
          summary: "Ancient rock paintings depicting Jataka tales.",
          status: "changes_requested",
          heritage_type: "tangible",
          created_at: new Date(Date.now() - 5000000).toISOString()
        }
      ];

      return statusFilter === "all" ? mocks : mocks.filter((m) => m.status === statusFilter);
    }
  });

  const sortedList = [...(list || [])].sort((a, b) => {
    const timeA = new Date(a.created_at).getTime();
    const timeB = new Date(b.created_at).getTime();
    return sortOrder === "newest" ? timeB - timeA : timeA - timeB;
  });

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            My Contributions
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Manage your drafts, submit new ones, or make changes requested by moderators.
          </p>
        </div>
        <Link href="/dashboard/contributions/new">
          <Button variant="primary" size="sm">
            Propose Monument
          </Button>
        </Link>
      </div>

      {/* Filter and Sort bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-charcoal/5 dark:border-cream/5 pb-2">
        <div className="flex flex-wrap gap-1.5">
          {statuses.map((st) => (
            <button
              key={st.id}
              onClick={() => setStatusFilter(st.id)}
              className={`px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-all ${
                statusFilter === st.id
                  ? "bg-primary text-cream border-primary shadow-sm"
                  : "bg-transparent text-charcoal/70 border-charcoal/15 dark:text-cream/70 dark:border-cream/15 hover:bg-charcoal/5"
              }`}
            >
              {st.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase">Sort By:</span>
          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value as any)}
            className="px-2 py-1 text-xs border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream"
          >
            <option value="newest">Newest</option>
            <option value="oldest">Oldest</option>
          </select>
        </div>
      </div>

      {/* Grid listing */}
      {isLoading ? (
        <div className="space-y-4">
          <Skeleton className="h-20 w-full" />
          <Skeleton className="h-20 w-full" />
        </div>
      ) : sortedList.length > 0 ? (
        <div className="w-full border rounded-lg divide-y divide-charcoal/10 dark:divide-cream/10 bg-cream dark:bg-charcoal overflow-hidden shadow-sm">
          {sortedList.map((item) => (
            <div key={item.id} className="p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 transition-colors hover:bg-primary/5 dark:hover:bg-cream/5">
              <div className="space-y-1.5 max-w-xl text-left">
                <div className="flex items-center gap-2 flex-wrap">
                  <h3 className="font-bold text-base sm:text-lg text-primary dark:text-cream leading-none">
                    {item.title}
                  </h3>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase border tracking-wider ${
                      item.status === "draft"
                        ? "bg-secondary/15 text-secondary border-secondary/20"
                        : item.status === "changes_requested"
                        ? "bg-alert/15 text-alert border-alert/20"
                        : "bg-primary/15 text-primary border-primary/20"
                    }`}
                  >
                    {item.status.replace("_", " ")}
                  </span>
                </div>
                {item.summary && (
                  <p className="text-xs sm:text-sm text-charcoal/70 dark:text-cream/70 line-clamp-1">
                    {item.summary}
                  </p>
                )}
              </div>

              <div className="flex gap-2.5 w-full sm:w-auto shrink-0 justify-end">
                {item.status === "draft" || item.status === "changes_requested" ? (
                  <Link href={`/dashboard/contributions/${item.id}/edit`} className="flex-1 sm:flex-initial">
                    <Button variant="outline" size="sm" className="w-full">
                      Edit
                    </Button>
                  </Link>
                ) : (
                  <Link href={`/dashboard/contributions/${item.id}`} className="flex-1 sm:flex-initial">
                    <Button variant="outline" size="sm" className="w-full">
                      Track
                    </Button>
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <EmptyState
          title="No Contributions"
          description="You haven't proposed any historical entries under this status yet."
          actionLabel="Propose New Entry"
          onAction={() => router.push("/dashboard/contributions/new")}
        />
      )}
    </main>
  );
}
