// apps/frontend/app/dashboard/contributions/[id]/edit/page.tsx

"use client";

import React from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { contributionService } from "@/services/contribution";
import ContributionEditor from "@/components/dashboard/ContributionEditor";
import { DetailSkeleton } from "@/components/ui/Skeletons";
import { Button } from "@/components/ui/Button";

export default function EditContributionPage() {
  const params = useParams();
  const router = useRouter();
  const id = typeof params.id === "string" ? params.id : "";

  const { data: item, isLoading } = useQuery({
    queryKey: ["editContributionDetail", id],
    queryFn: async () => {
      try {
        return await contributionService.getContributionById(id);
      } catch (err) {
        console.warn("Backend unavailable, loading mock edit contribution.");
      }

      // Mock database matching listings
      const mockDb: Record<string, any> = {
        "1": {
          id: "1",
          title: "Gateway of India",
          summary: "Grand Indo-Saracenic arch in Mumbai.",
          description: "The Gateway of India is an arch-monument built in the early twentieth century in the city of Bombay (now Mumbai), India. It was erected to commemorate the landing in December 1911 at Apollo Bunder of King-Emperor George V and Queen-Empress Mary, the first British monarch to visit India.",
          status: "draft",
          heritage_type: "tangible",
          location: { latitude: 18.9220, longitude: 72.8347, address: "Apollo Bunder, Colaba, Mumbai" }
        },
        "3": {
          id: "3",
          title: "Ajanta Cave Paintings",
          summary: "Ancient rock paintings depicting Jataka tales.",
          description: "Rock-cut Buddhist cave monuments featuring frescoes depicting religious stories and traditional Indian arts.",
          status: "changes_requested",
          heritage_type: "tangible",
          location: { latitude: 20.5526, longitude: 75.7033, address: "Aurangabad, Maharashtra" }
        }
      };

      return mockDb[id] || mockDb["1"];
    }
  });

  if (isLoading) {
    return <DetailSkeleton />;
  }

  if (!item) {
    return (
      <div className="py-20 text-center space-y-4">
        <h2 className="text-xl font-bold">Draft Profile Not Found</h2>
        <Button onClick={() => router.push("/dashboard/contributions")} variant="primary">
          Back to list
        </Button>
      </div>
    );
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="text-left pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Edit Proposal: {item.title}
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60">
          Modify your proposed entry, resolve requested changes, and resubmit for review.
        </p>
      </div>

      <ContributionEditor id={id} initialValues={item} />
    </main>
  );
}
