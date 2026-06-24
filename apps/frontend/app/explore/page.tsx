// apps/frontend/app/explore/page.tsx

"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { useAuthStore } from "../../stores/auth";
import { heritageService } from "../../services/heritage";
import { Tabs } from "../../components/ui/Tabs";
import { Badge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";
import { EmptyState } from "../../components/ui/EmptyState";
import { GridSkeleton } from "../../components/ui/Skeletons";
import Link from "next/link";
import { Button } from "../../components/ui/Button";

export default function ExplorePage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);
  const [activeCategory, setActiveCategory] = useState<string>("all");
  const [activePeriod, setActivePeriod] = useState<string>("all");
  const [activeStatus, setActiveStatus] = useState<string>("all");

  const categories = [
    { id: "all", label: "All Types" },
    { id: "monuments", label: "Monuments" },
    { id: "performing-arts", label: "Performing Arts" },
    { id: "festivals", label: "Festivals" },
    { id: "crafts", label: "Crafts" }
  ];

  const periods = [
    { id: "all", label: "All Eras" },
    { id: "ancient", label: "Ancient" },
    { id: "medieval", label: "Medieval" },
    { id: "colonial", label: "Colonial" },
    { id: "modern", label: "Modern" }
  ];

  const statuses = [
    { id: "all", label: "All Statuses" },
    { id: "intact", label: "Intact" },
    { id: "endangered", label: "Endangered" },
    { id: "ruins", label: "Ruins" },
    { id: "lost", label: "Lost" }
  ];

  // Fetch categories & periods dynamically from backend, with local fallbacks
  const { data: dbCategories } = useQuery({
    queryKey: ["categories"],
    queryFn: () => heritageService.getCategories().catch(() => [])
  });

  const { data: dbPeriods } = useQuery({
    queryKey: ["periods"],
    queryFn: () => heritageService.getHistoricalPeriods().catch(() => [])
  });

  // Query assets based on active filters
  const { data: assets, isLoading, refetch } = useQuery({
    queryKey: ["exploreAssets", activeCategory, activePeriod, activeStatus],
    queryFn: async () => {
      try {
        const params: Record<string, any> = { visibility_level: "public" };
        if (activeCategory !== "all") params.category_slug = activeCategory;
        if (activePeriod !== "all") params.period_name = activePeriod;
        if (activeStatus !== "all") params.preservation_status = activeStatus;
        
        const res = await heritageService.getAssets(params);
        if (res) return res;
      } catch (err) {
        console.warn("Backend failed on explore search, rendering mock assets list.");
      }
      
      // Fallback local mock data
      const mockList = [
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
        },
        {
          id: "2",
          asset_code: "BHN-002",
          title: "Kathakali Classical Dance",
          slug: "kathakali-dance",
          summary: "A story play genre of art, distinguished by the elaborately colorful make-up and costumes.",
          heritage_type: "intangible" as const,
          preservation_status: "intact" as const,
          visibility_level: "public" as const,
          verification_status: "verified" as const,
          category: { id: "c2", name: "Performing Arts", slug: "performing-arts" },
          historical_period: { id: "p2", name: "Medieval India" },
          location: { id: "l2", latitude: 10.8505, longitude: 76.2711, address: "Kerala, India" },
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: "3",
          asset_code: "BHN-003",
          title: "Hampi Ruins",
          slug: "hampi-ruins",
          summary: "The capital of the Vijayanagara Empire, featuring grand temples and palaces.",
          heritage_type: "tangible" as const,
          preservation_status: "ruins" as const,
          visibility_level: "public" as const,
          verification_status: "verified" as const,
          category: { id: "c3", name: "Monuments", slug: "monuments" },
          historical_period: { id: "p3", name: "Medieval India" },
          location: { id: "l3", latitude: 15.3350, longitude: 76.4600, address: "Hampi, Karnataka" },
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: "4",
          asset_code: "BHN-004",
          title: "Ajanta Caves Paintings",
          slug: "ajanta-caves",
          summary: "Rock-cut Buddhist cave monuments featuring masterpieces of Buddhist religious art.",
          heritage_type: "tangible" as const,
          preservation_status: "endangered" as const,
          visibility_level: "public" as const,
          verification_status: "verified" as const,
          category: { id: "c1", name: "Monuments", slug: "monuments" },
          historical_period: { id: "p4", name: "Ancient India" },
          location: { id: "l4", latitude: 20.5526, longitude: 75.7033, address: "Aurangabad, Maharashtra" },
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
      ];

      return mockList.filter((item) => {
        if (activeCategory !== "all" && item.category.slug !== activeCategory) return false;
        if (activePeriod !== "all" && !item.historical_period.name.toLowerCase().includes(activePeriod)) return false;
        if (activeStatus !== "all" && item.preservation_status !== activeStatus) return false;
        return true;
      });
    }
  });

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1 text-left">
          <h1 className="text-3xl sm:text-4xl font-bold font-display text-primary dark:text-cream">
            Heritage Preservation Registry
          </h1>
          <p className="text-sm sm:text-base text-charcoal/60 dark:text-cream/60 max-w-xl">
            Browse, filter, and inspect tangible monuments and intangible cultural traditions from all periods.
          </p>
        </div>
        <div className="flex gap-2.5">
          <Link href="/explore/map">
            <Button variant="primary" size="sm">🗺️ Explore Map</Button>
          </Link>
          <Link href="/explore/nearby">
            <Button variant="outline" size="sm">📍 Find Nearby</Button>
          </Link>
        </div>
      </div>

      {/* Filter Segment (Category Pills) */}
      <div className="flex flex-wrap gap-2 pb-2 border-b border-charcoal/10 dark:border-cream/10">
        {categories.map((cat) => (
          <button
            key={cat.id}
            onClick={() => setActiveCategory(cat.id)}
            className={`px-4 py-1.5 rounded-full text-xs sm:text-sm font-semibold border transition-all ${
              activeCategory === cat.id
                ? "bg-primary text-cream border-primary shadow-sm"
                : "bg-cream/40 text-charcoal/70 border-charcoal/20 dark:bg-charcoal/20 dark:text-cream/70 dark:border-cream/20 hover:bg-charcoal/5"
            }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      {/* Grid Filter Options (Periods & Status) */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        {/* Era Navigation tabs */}
        <Tabs items={periods} activeTabId={activePeriod} onChange={setActivePeriod} />

        {/* Status Dropdown Filter */}
        <div className="flex items-center gap-2 text-left md:self-end">
          <span className="text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase">Status:</span>
          <div className="flex gap-1.5">
            {statuses.map((st) => (
              <button
                key={st.id}
                onClick={() => setActiveStatus(st.id)}
                className={`px-3 py-1 rounded text-xs font-semibold border transition-all ${
                  activeStatus === st.id
                    ? "bg-secondary text-cream border-secondary"
                    : "bg-transparent text-charcoal/60 border-charcoal/10 dark:text-cream/60 dark:border-cream/10 hover:bg-charcoal/5"
                }`}
              >
                {st.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Listing Content Grid */}
      {isLoading ? (
        <GridSkeleton count={6} />
      ) : assets && assets.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {assets.map((asset) => (
            <Card key={asset.id} asset={asset} href={`/heritage/${asset.slug}`} />
          ))}
        </div>
      ) : (
        <EmptyState
          title="No Heritage Found"
          description="Try broadening your criteria or resetting active category and historical era filters."
          actionLabel="Reset Filters"
          onAction={() => {
            setActiveCategory("all");
            setActivePeriod("all");
            setActiveStatus("all");
          }}
        />
      )}
    </main>
  );
}
