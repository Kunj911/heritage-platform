// apps/frontend/app/saved/page.tsx

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { Card } from "../../components/ui/Card";
import { EmptyState } from "../../components/ui/EmptyState";

export default function SavedPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuthStore();

  useEffect(() => {
    if (!isAuthenticated && !isLoading) {
      router.push("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="animate-pulse space-y-4 max-w-md w-full">
          <div className="h-6 w-24 bg-charcoal/10 rounded mx-auto" />
          <div className="h-40 w-full bg-charcoal/10 rounded" />
        </div>
      </div>
    );
  }

  // Local premium mock bookmarks
  const savedAssets = [
    {
      id: "1",
      asset_code: "BHN-001",
      title: "Taj Mahal",
      slug: "taj-mahal",
      summary: "An immense mausoleum of white marble, built in Agra by Mughal emperor Shah Jahan.",
      heritage_type: "tangible" as const,
      preservation_status: "intact" as const,
      visibility_level: "public" as const,
      verification_status: "verified" as const,
      category: { id: "c1", name: "Monuments", slug: "monuments" },
      historical_period: { id: "p1", name: "Medieval India" },
      location: { id: "l1", latitude: 27.1751, longitude: 78.0421, address: "Agra, Uttar Pradesh" },
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    }
  ];

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Saved Collections
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60">
          Your bookmarked monuments, folklore tales, and traditional archives.
        </p>
      </div>

      {savedAssets.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {savedAssets.map((asset) => (
            <Card key={asset.id} asset={asset} href={`/heritage/${asset.slug}`} />
          ))}
        </div>
      ) : (
        <EmptyState
          title="No Bookmarks Saved"
          description="Browse the registry and click save on items to compile your personal heritage collection."
          actionLabel="Explore Monuments"
          onAction={() => router.push("/explore")}
        />
      )}
    </main>
  );
}
