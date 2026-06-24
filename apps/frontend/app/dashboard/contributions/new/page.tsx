// apps/frontend/app/dashboard/contributions/new/page.tsx

"use client";

import React, { useState, useEffect } from "react";
import ContributionEditor from "@/components/dashboard/ContributionEditor";

export default function NewContributionPage() {
  const [draftId, setDraftId] = useState<string | null>(null);

  useEffect(() => {
    // Generate a unique draft ID on client side
    setDraftId(Math.random().toString(36).substring(2, 11));
  }, []);

  if (!draftId) return null;

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="text-left pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Propose Heritage Entry
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60">
          Create a draft, populate description contexts, and submit when ready.
        </p>
      </div>

      <ContributionEditor id={draftId} />
    </main>
  );
}
