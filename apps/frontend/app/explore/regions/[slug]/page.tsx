// apps/frontend/app/explore/regions/[slug]/page.tsx

"use client";

import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { heritageService } from "../../../../services/heritage";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { GridSkeleton } from "@/components/ui/Skeletons";

export default function ExploreRegionPage() {
  const params = useParams();
  const router = useRouter();
  const slug = typeof params.slug === "string" ? params.slug : "";

  // Convert slug to regional display name
  const regionName = slug
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");

  const { data: assets, isLoading } = useQuery({
    queryKey: ["regionAssets", slug],
    queryFn: async () => {
      try {
        return await heritageService.getAssets({ region: regionName });
      } catch (err) {
        console.warn("Backend unavailable, loading mock regional assets.");
      }

      // Mock regional assets mapping
      return [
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
          location: { id: "l1", latitude: 27.1751, longitude: 78.0421, address: "Agra, Uttar Pradesh", region: "Uttar Pradesh" },
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
      ].filter((item) => item.location.region.toLowerCase().replace(" ", "-") === slug);
    }
  });

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <Badge variant="secondary">Regional Hub</Badge>
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            {regionName} Heritage Collection
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Explore monuments and intangible cultural items cataloged inside {regionName}.
          </p>
        </div>
        <Button onClick={() => router.push("/explore/map")} variant="outline" size="sm">
          🗺️ View Region On Map
        </Button>
      </div>

      {/* Grid List */}
      {isLoading ? (
        <GridSkeleton count={3} />
      ) : assets && assets.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {assets.map((asset) => (
            <Card key={asset.id} asset={asset} href={`/heritage/${asset.slug}`} />
          ))}
        </div>
      ) : (
        <EmptyState
          title="No Regional Heritage Mapped"
          description={`We haven't indexed any active heritage assets under the region ${regionName} yet.`}
          actionLabel="Explore Other Regions"
          onAction={() => router.push("/explore")}
        />
      )}
    </main>
  );
}
