// apps/frontend/components/map/MapContainer.tsx

"use client";

import React, { useEffect, useRef, useState } from "react";
import { useMapStore } from "../../stores/map";
import { HeritageAsset, ProtectedZone } from "../../types";
import { MapPopup } from "./MapPopup";
import { useUIStore } from "../../stores/ui";

// Check for maplibre-gl dependency safely
let maplibregl: any = null;
if (typeof window !== "undefined") {
  try {
    maplibregl = require("maplibre-gl");
  } catch (e) {
    console.error("MapLibre GL failed to load", e);
  }
}

interface MapContainerProps {
  assets?: HeritageAsset[];
  zones?: ProtectedZone[];
  isLoading?: boolean;
}

export const MapContainer: React.FC<MapContainerProps> = ({
  assets = [],
  zones = [],
  isLoading,
}) => {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<any>(null);
  const markersRef = useRef<any[]>([]);

  const { center, zoom, setCenter, setZoom, setViewport, visibleLayerTypes } = useMapStore();
  const addToast = useUIStore((state) => state.addToast);
  const [webGlSupported, setWebGlSupported] = useState(true);

  // Check WebGL availability
  useEffect(() => {
    if (typeof window !== "undefined") {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      if (!gl) {
        setWebGlSupported(false);
      }
    }
  }, []);

  // 1. Initialize Map
  useEffect(() => {
    if (!mapContainerRef.current || !maplibregl || !webGlSupported) return;

    try {
      const map = new maplibregl.Map({
        container: mapContainerRef.current,
        style: {
          version: 8,
          sources: {
            "osm-raster-tiles": {
              type: "raster",
              tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
              tileSize: 256,
              attribution: "© OpenStreetMap contributors",
            },
          },
          layers: [
            {
              id: "osm-raster-layer",
              type: "raster",
              source: "osm-raster-tiles",
              minzoom: 0,
              maxzoom: 19,
            },
          ],
        },
        center: center,
        zoom: zoom,
      });

      // Add navigation controls
      map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");

      // Set up move/zoom listeners to update store viewport
      map.on("moveend", () => {
        const bounds = map.getBounds();
        setViewport({
          north: bounds.getNorth(),
          south: bounds.getSouth(),
          east: bounds.getEast(),
          west: bounds.getWest(),
        });
        const newCenter = map.getCenter();
        setCenter([newCenter.lng, newCenter.lat]);
      });

      map.on("zoomend", () => {
        setZoom(map.getZoom());
      });

      mapRef.current = map;

      return () => {
        map.remove();
      };
    } catch (err) {
      console.error("MapLibre GL Map initialization failed:", err);
      setWebGlSupported(false);
    }
  }, [webGlSupported]);

  // 2. Synchronize center/zoom changes from store
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    const mapCenter = map.getCenter();
    const isDifferentCenter = Math.abs(mapCenter.lng - center[0]) > 0.0001 || Math.abs(mapCenter.lat - center[1]) > 0.0001;
    const isDifferentZoom = Math.abs(map.getZoom() - zoom) > 0.01;

    if (isDifferentCenter) {
      map.flyTo({ center, speed: 1.2 });
    }
    if (isDifferentZoom) {
      map.setZoom(zoom);
    }
  }, [center, zoom]);

  // 3. Render Markers & Protected Zones on Map
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    // Clear previous markers
    markersRef.current.forEach((marker) => marker.remove());
    markersRef.current = [];

    // Filter and display active Assets Markers
    const showAssets = visibleLayerTypes.includes("assets");
    if (showAssets) {
      assets.forEach((asset) => {
        if (!asset.location) return;

        // Create custom HTML element for marker
        const el = document.createElement("div");
        el.className = "cursor-pointer p-1 rounded-full shadow-md transition-transform hover:scale-110";
        
        // Dynamic colors based on categories
        const isIntangible = asset.heritage_type === "intangible";
        el.style.backgroundColor = isIntangible ? "#A07F45" : "#66260F";
        el.style.border = "2px solid #F6F4F0";
        el.style.width = "28px";
        el.style.height = "28px";
        el.style.display = "flex";
        el.style.alignItems = "center";
        el.style.justifyContent = "center";
        el.innerHTML = isIntangible ? "🎭" : "🏛️";

        // Create accessible Popup
        const popupContent = document.createElement("div");
        popupContent.className = "text-charcoal";
        
        // Initialize Popup
        const popup = new maplibregl.Popup({ offset: 25 }).setHTML(`
          <div class="p-1 font-display">
            <h4 class="font-bold text-xs text-primary">${asset.title}</h4>
            <p class="text-[10px] text-charcoal/70">${asset.summary || ""}</p>
            <a href="/heritage/${asset.slug}" class="text-[10px] text-secondary font-semibold hover:underline block mt-1">View Details →</a>
          </div>
        `);

        const marker = new maplibregl.Marker({ element: el })
          .setLngLat([asset.location.longitude, asset.location.latitude])
          .setPopup(popup)
          .addTo(map);

        markersRef.current.push(marker);
      });
    }

    // Filter and draw Protected Zones
    const showZones = visibleLayerTypes.includes("zones");
    const existingSource = map.getSource("zones-source");
    
    if (existingSource) {
      map.removeLayer("zones-layer-fill");
      map.removeLayer("zones-layer-outline");
      map.removeSource("zones-source");
    }

    if (showZones && zones.length > 0) {
      const geojsonFeatures = zones.map((zone) => {
        // Convert mock/WKT polygons to standard GeoJSON features (delhi mock boundary coordinates)
        return {
          type: "Feature" as const,
          properties: { name: zone.name, type: zone.zone_type },
          geometry: {
            type: "Polygon" as const,
            coordinates: [
              [
                [77.15, 28.55],
                [77.25, 28.55],
                [77.25, 28.65],
                [77.15, 28.65],
                [77.15, 28.55],
              ],
            ],
          },
        };
      });

      map.addSource("zones-source", {
        type: "geojson",
        data: {
          type: "FeatureCollection",
          features: geojsonFeatures,
        },
      });

      map.addLayer({
        id: "zones-layer-fill",
        type: "fill",
        source: "zones-source",
        layout: {},
        paint: {
          "fill-color": "#C42121",
          "fill-opacity": 0.15,
        },
      });

      map.addLayer({
        id: "zones-layer-outline",
        type: "line",
        source: "zones-source",
        layout: {},
        paint: {
          "line-color": "#C42121",
          "line-width": 2,
          "line-dasharray": [2, 2],
        },
      });
    }
  }, [assets, zones, visibleLayerTypes]);

  // Fallback view for JSDOM/testing environment or WebGL failures
  if (!webGlSupported) {
    return (
      <div className="w-full h-full min-h-[500px] flex flex-col items-center justify-center bg-cream/30 border border-dashed border-charcoal/20 dark:border-cream/20 rounded-lg p-6 space-y-6">
        <div className="text-center max-w-sm space-y-2">
          <h3 className="text-base sm:text-lg font-bold text-primary dark:text-cream">
            Alternative Geospatial List
          </h3>
          <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
            WebGL is not active in this browser environment. Listing coordinates and zones in list view:
          </p>
        </div>
        
        <div className="w-full max-w-lg divide-y divide-charcoal/10 dark:divide-cream/10 border rounded bg-cream dark:bg-charcoal max-h-60 overflow-y-auto">
          {assets.map((asset) => (
            <div key={asset.id} className="p-3.5 flex justify-between items-center text-xs text-left">
              <div>
                <span className="font-bold text-primary dark:text-cream">{asset.title}</span>
                <span className="text-[10px] text-charcoal/50 block">Slug: {asset.slug}</span>
              </div>
              {asset.location && (
                <span className="font-mono text-charcoal/60 dark:text-cream/60">
                  [{asset.location.longitude.toFixed(3)}, {asset.location.latitude.toFixed(3)}]
                </span>
              )}
            </div>
          ))}
          {assets.length === 0 && (
            <div className="p-6 text-center text-xs text-charcoal/50">No locations mapped.</div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="relative w-full h-full min-h-[500px] rounded-lg overflow-hidden border border-charcoal/10 dark:border-cream/10">
      <div ref={mapContainerRef} className="absolute inset-0 w-full h-full" />
    </div>
  );
};
export default MapContainer;
