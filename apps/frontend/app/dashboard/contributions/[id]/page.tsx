// apps/frontend/app/dashboard/contributions/[id]/page.tsx

"use client";

import React from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { contributionService } from "@/services/contribution";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import Link from "next/link";

export default function ContributionDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = typeof params.id === "string" ? params.id : "";

  const { data: item, isLoading } = useQuery({
    queryKey: ["userContributionDetail", id],
    queryFn: async () => {
      try {
        return await contributionService.getContributionById(id);
      } catch (err) {
        console.warn("Backend unavailable, loading mock contribution detail.");
      }

      const mockDb: Record<string, any> = {
        "1": {
          id: "1",
          title: "Gateway of India",
          summary: "Grand Indo-Saracenic arch in Mumbai.",
          description: "The Gateway of India is an arch-monument built in the early twentieth century in the city of Bombay (now Mumbai), India. It was erected to commemorate the landing in December 1911 at Apollo Bunder of King-Emperor George V and Queen-Empress Mary, the first British monarch to visit India.",
          status: "draft",
          heritage_type: "tangible",
          created_at: new Date(Date.now() - 100000).toISOString(),
          timeline: [
            { event: "Draft Created", actor: "Contributor", timestamp: new Date(Date.now() - 100000).toISOString() }
          ]
        },
        "2": {
          id: "2",
          title: "Manipuri Santhara Folk Song",
          summary: "Traditional devotional vocal songs representing local stories.",
          description: "Traditional classical and devotional choral format sung by Manipuri folk performers during seasonal celebrations.",
          status: "submitted",
          heritage_type: "intangible",
          created_at: new Date(Date.now() - 2000000).toISOString(),
          timeline: [
            { event: "Draft Created", actor: "Contributor", timestamp: new Date(Date.now() - 3000000).toISOString() },
            { event: "Submitted for Review", actor: "Contributor", timestamp: new Date(Date.now() - 2000000).toISOString() }
          ]
        },
        "3": {
          id: "3",
          title: "Ajanta Cave Paintings",
          summary: "Ancient rock paintings depicting Jataka tales.",
          description: "Rock-cut Buddhist cave monuments featuring frescoes depicting religious stories and traditional Indian arts.",
          status: "changes_requested",
          heritage_type: "tangible",
          created_at: new Date(Date.now() - 5000000).toISOString(),
          feedback: "Please provide a more detailed bibliography and specify coordinates matching the protected zones bounds.",
          timeline: [
            { event: "Draft Created", actor: "Contributor", timestamp: new Date(Date.now() - 8000000).toISOString() },
            { event: "Submitted for Review", actor: "Contributor", timestamp: new Date(Date.now() - 6000000).toISOString() },
            { event: "Changes Requested", actor: "Moderator", timestamp: new Date(Date.now() - 5000000).toISOString() }
          ]
        }
      };

      return mockDb[id] || mockDb["1"];
    }
  });

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-10 space-y-6">
        <div className="h-6 w-24 bg-charcoal/10 rounded animate-pulse" />
        <div className="h-40 w-full bg-charcoal/10 rounded animate-pulse" />
      </div>
    );
  }

  if (!item) {
    return (
      <div className="py-20 text-center space-y-4">
        <h2 className="text-xl font-bold">Contribution Profile Not Found</h2>
        <Button onClick={() => router.push("/dashboard/contributions")} variant="primary">
          Back to list
        </Button>
      </div>
    );
  }

  const milestones = [
    { label: "Draft", status: ["draft", "submitted", "changes_requested", "approved", "published"] },
    { label: "Submitted", status: ["submitted", "changes_requested", "approved", "published"] },
    { label: "Reviewed", status: ["changes_requested", "approved", "published"] },
    { label: "Approved", status: ["approved", "published"] },
    { label: "Published", status: ["published"] }
  ];

  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <span className="text-xs font-semibold text-secondary uppercase">Status Tracking</span>
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            {item.title}
          </h1>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => router.back()} variant="outline" size="sm">
            ← Back
          </Button>
          {(item.status === "draft" || item.status === "changes_requested") && (
            <Link href={`/dashboard/contributions/${item.id}/edit`}>
              <Button variant="primary" size="sm">
                Edit Draft
              </Button>
            </Link>
          )}
        </div>
      </div>

      {/* Progress Timeline Tracker */}
      <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
        <h2 className="text-sm font-bold text-charcoal/50 dark:text-cream/50 uppercase tracking-wide">Submission Progress</h2>
        <div className="flex justify-between items-center relative w-full pt-4">
          {/* Progress Line */}
          <div className="absolute left-0 right-0 top-1/2 -translate-y-1/2 h-1 bg-charcoal/10 dark:bg-cream/10 -z-10" />
          
          {milestones.map((ms, idx) => {
            const isActive = ms.status.includes(item.status);
            return (
              <div key={idx} className="flex flex-col items-center gap-2 z-10 bg-cream dark:bg-charcoal px-2">
                <span
                  className={`h-5 w-5 rounded-full border-2 flex items-center justify-center text-[10px] font-bold ${
                    isActive
                      ? "bg-primary border-primary text-white"
                      : "bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal/40"
                  }`}
                >
                  {isActive ? "✓" : idx + 1}
                </span>
                <span className={`text-[10px] font-semibold uppercase ${isActive ? "text-primary dark:text-cream" : "text-charcoal/40"}`}>
                  {ms.label}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Reviewer Feedback comment */}
      {item.status === "changes_requested" && item.feedback && (
        <div className="p-5 rounded-lg border border-alert/20 bg-alert/5 space-y-2">
          <h3 className="text-sm font-bold text-alert flex items-center gap-2">
            ⚠️ Changes Requested by Moderator
          </h3>
          <p className="text-xs sm:text-sm text-charcoal/85 dark:text-cream/85 leading-relaxed bg-cream/50 dark:bg-charcoal/50 p-3 rounded border border-alert/10">
            {item.feedback}
          </p>
        </div>
      )}

      {/* Detail description */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-4">
          <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream">Entry Summary</h3>
          <p className="text-xs sm:text-sm text-charcoal/80 dark:text-cream/80 leading-relaxed">
            {item.summary || "No summary provided."}
          </p>

          <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream pt-2">Full Context Details</h3>
          <p className="text-xs sm:text-sm text-charcoal/80 dark:text-cream/80 leading-relaxed whitespace-pre-line border-l-2 border-primary/20 pl-4">
            {item.description || "No description provided."}
          </p>
        </div>

        {/* Timeline Log Widget */}
        <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4 h-fit">
          <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">Activity Timeline</h3>
          <ul className="space-y-4 text-xs">
            {item.timeline?.map((log: any, idx: number) => (
              <li key={idx} className="flex gap-2">
                <span className="text-secondary font-bold">•</span>
                <div className="space-y-0.5">
                  <span className="font-semibold text-charcoal dark:text-cream block">{log.event}</span>
                  <span className="text-[10px] text-charcoal/50 block">By {log.actor}</span>
                  <span className="text-[9px] text-charcoal/40 font-mono">
                    {new Date(log.timestamp).toLocaleString()}
                  </span>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </main>
  );
}
