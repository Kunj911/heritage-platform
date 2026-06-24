// apps/frontend/app/explore/nearby/page.tsx

"use client";

import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { heritageService } from "../../../services/heritage";
import { useUIStore } from "../../../stores/ui";
import { Card } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { EmptyState } from "../../../components/ui/EmptyState";
import { GridSkeleton } from "../../../components/ui/Skeletons";

export default function ExploreNearbyPage() {
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null);
  const [radius, setRadius] = useState<number>(50); // radius in km
  const [sortBy, setSortBy] = useState<"distance" | "verification">("distance");
  const addToast = useUIStore((state) => state.addToast);

  const requestLocation = () => {
    if (!navigator.geolocation) {
      addToast("error", "Geolocation is not supported by your browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lon: pos.coords.longitude });
        addToast("success", "Located successfully!");
      },
      (err) => {
        addToast("error", `Geolocation error: ${err.message}. Using default mock location.`);
        // Fallback to Delhi coordinates if location is blocked in headless/test environments
        setCoords({ lat: 28.6139, lon: 77.2090 });
      }
    );
  };

  useEffect(() => {
    requestLocation();
  }, []);

  const { data: nearbyItems, isLoading, refetch } = useQuery({
    queryKey: ["nearbyAssets", coords, radius],
    queryFn: async () => {
      if (!coords) return [];
      try {
        const radiusMeters = radius * 1000;
        const res = await heritageService.getNearbyAssets(coords.lat, coords.lon, radiusMeters);
        if (res) return res;
      } catch (err) {
        console.warn("Backend unavailable, loading mock nearby assets.");
      }

      // Mock radius-search results
      return [
        {
          distance_meters: 1200,
          asset: {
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
            location: { id: "l1", latitude: 27.1751, longitude: 78.0421, address: "Agra, Uttar Pradesh" }
          }
        },
        {
          distance_meters: 8400,
          asset: {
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
            location: { id: "l3", latitude: 15.3350, longitude: 76.4600, address: "Hampi, Karnataka" }
          }
        }
      ];
    },
    enabled: !!coords
  });

  const sortedItems = [...(nearbyItems || [])].sort((a: any, b: any) => {
    if (sortBy === "distance") {
      return a.distance_meters - b.distance_meters;
    }
    // Sort by verification status
    return a.asset.verification_status === "verified" ? -1 : 1;
  });

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            Nearby Heritage Discovery
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Find monuments and traditions located in your vicinity.
          </p>
        </div>
        <Button onClick={requestLocation} variant="outline" size="sm">
          📍 Relocate Me
        </Button>
      </div>

      {coords ? (
        <div className="space-y-6">
          {/* Controls Bar */}
          <div className="flex flex-col sm:flex-row sm:items-center gap-4 bg-primary/5 dark:bg-cream/5 p-4 rounded-lg border border-charcoal/5 dark:border-cream/5">
            {/* Radius Slider */}
            <div className="flex-1 flex flex-col space-y-1">
              <span className="text-xs font-semibold text-charcoal/60 dark:text-cream/60">
                Search Radius: {radius} km
              </span>
              <input
                type="range"
                min="5"
                max="200"
                step="5"
                value={radius}
                onChange={(e) => setRadius(parseInt(e.target.value))}
                className="w-full h-1 bg-charcoal/20 rounded-lg appearance-none cursor-pointer accent-secondary"
              />
            </div>

            {/* Sorting */}
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold text-charcoal/60 dark:text-cream/60">Sort By:</span>
              <div className="flex gap-1.5">
                {(["distance", "verification"] as const).map((s) => (
                  <button
                    key={s}
                    onClick={() => setSortBy(s)}
                    className={`px-3 py-1 rounded text-xs font-semibold border capitalize transition-all ${
                      sortBy === s
                        ? "bg-secondary text-cream border-secondary"
                        : "border-charcoal/10 text-charcoal hover:bg-charcoal/5 dark:border-cream/10 dark:text-cream"
                    }`}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Results list */}
          {isLoading ? (
            <GridSkeleton count={3} />
          ) : sortedItems && sortedItems.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {sortedItems.map((item: any) => (
                <div key={item.asset.id} className="relative group">
                  <Card asset={item.asset} href={`/heritage/${item.asset.slug}`} />
                  {/* Floating distance tag */}
                  <div className="absolute bottom-4 right-4 z-10 px-2.5 py-1 bg-black/75 text-white font-mono text-xs rounded">
                    {(item.distance_meters / 1000).toFixed(1)} km away
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState
              title="No Heritage Nearby"
              description={`We couldn't find any monuments or folklore within ${radius} km of your location.`}
              actionLabel="Increase Radius"
              onAction={() => setRadius(Math.min(radius + 50, 200))}
            />
          )}
        </div>
      ) : (
        <div className="py-20 text-center">
          <p className="text-sm text-charcoal/50">Awaiting GPS permissions to discover regional items...</p>
        </div>
      )}
    </main>
  );
}
