// apps/frontend/app/explore/map/page.tsx

"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { heritageService } from "../../../services/heritage";
import { useMapStore } from "../../../stores/map";
import { MapToolbar } from "../../../components/map/MapToolbar";
import { MapLayerControl } from "../../../components/map/MapLayerControl";
import { MapLegend } from "../../../components/map/MapLegend";
import { MapSearchBar } from "../../../components/map/MapSearchBar";
import { MapFilters } from "../../../components/map/MapFilters";
import { Button } from "../../../components/ui/Button";
import Link from "next/link";

// Load MapContainer dynamically with SSR disabled
const MapContainer = dynamic(
  () => import("../../../components/map/MapContainer"),
  { ssr: false, loading: () => (
    <div className="w-full h-[600px] flex items-center justify-center bg-cream/30 rounded-lg animate-pulse border border-charcoal/10">
      <span className="text-sm text-charcoal/60">Loading interactive map canvas...</span>
    </div>
  )}
);

export default function ExploreMapPage() {
  const { filters } = useMapStore();
  const [isFiltersOpen, setIsFiltersOpen] = useState(false);
  const [isLayersOpen, setIsLayersOpen] = useState(false);

  // Fetch assets
  const { data: assets, isLoading } = useQuery({
    queryKey: ["mapAssets", filters],
    queryFn: async () => {
      try {
        const params: Record<string, any> = { visibility_level: "public" };
        if (filters.heritage_type) params.heritage_type = filters.heritage_type;
        if (filters.preservation_status) params.preservation_status = filters.preservation_status;
        if (filters.historical_period_name) params.period_name = filters.historical_period_name;
        
        return await heritageService.getAssets(params);
      } catch (err) {
        console.warn("Backend unavailable, loading mock map assets.");
      }

      // Default mock assets plotted on map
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
          location: { id: "l2", latitude: 10.8505, longitude: 76.2711, address: "Cochin, Kerala" },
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
          location: { id: "l3", latitude: 15.3350, longitude: 76.4600, address: "Bellary, Karnataka" },
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
      ];
    }
  });

  // Fetch zones
  const { data: zones } = useQuery({
    queryKey: ["mapZones"],
    queryFn: async () => {
      // Mock archaeological zones
      return [
        {
          id: "z1",
          name: "Delhi Archaeological Sanctuary",
          zone_type: "protected",
          wkt_geometry: "POLYGON((77.15 28.55, 77.25 28.55, 77.25 28.65, 77.15 28.65, 77.15 28.55))",
          status: "active"
        }
      ];
    }
  });

  return (
    <main className="flex-1 flex flex-col relative w-full h-[calc(100vh-64px)] overflow-hidden">
      {/* Dynamic Map Canvas */}
      <div className="absolute inset-0 z-10 w-full h-full">
        <MapContainer assets={assets} zones={zones} isLoading={isLoading} />
      </div>

      {/* Floating GUI Panels (Overlays - pointer-events-none by default, children pointer-events-auto) */}
      <div className="absolute inset-0 z-20 flex flex-col justify-between p-4 pointer-events-none">
        
        {/* Top Control Bar */}
        <div className="flex justify-between items-start gap-4">
          <div className="flex flex-col gap-2">
            <MapSearchBar />
            <div className="flex gap-2">
              <Button
                onClick={() => setIsFiltersOpen(!isFiltersOpen)}
                variant="outline"
                size="sm"
                className="bg-cream dark:bg-charcoal py-1 px-3 shadow-md pointer-events-auto text-xs font-semibold"
              >
                Filters {isFiltersOpen ? "▲" : "▼"}
              </Button>
              <Button
                onClick={() => setIsLayersOpen(!isLayersOpen)}
                variant="outline"
                size="sm"
                className="bg-cream dark:bg-charcoal py-1 px-3 shadow-md pointer-events-auto text-xs font-semibold"
              >
                Layers {isLayersOpen ? "▲" : "▼"}
              </Button>
            </div>
          </div>

          <Link href="/explore" className="pointer-events-auto">
            <Button variant="primary" size="sm" className="shadow-md">
              Grid View
            </Button>
          </Link>
        </div>

        {/* Mid Options Panels (Filters / Layers Drawer) */}
        <div className="flex flex-col sm:flex-row items-start gap-4 my-auto self-start">
          {isFiltersOpen && <MapFilters />}
          {isLayersOpen && <MapLayerControl />}
        </div>

        {/* Bottom Options Panels */}
        <div className="flex justify-between items-end w-full">
          <MapLegend />
          <MapToolbar />
        </div>
      </div>
    </main>
  );
}
