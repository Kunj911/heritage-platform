// apps/frontend/components/map/MapToolbar.tsx

"use client";

import React from "react";
import { useMapStore } from "../../stores/map";
import { useUIStore } from "../../stores/ui";

interface MapToolbarProps {
  onRecenter?: () => void;
}

export const MapToolbar: React.FC<MapToolbarProps> = ({ onRecenter }) => {
  const { zoom, setZoom, resetMap, setUserLocation, setCenter } = useMapStore();
  const addToast = useUIStore((state) => state.addToast);

  const handleZoomIn = () => setZoom(Math.min(zoom + 1, 20));
  const handleZoomOut = () => setZoom(Math.max(zoom - 1, 1));

  const handleLocateMe = () => {
    if (!navigator.geolocation) {
      addToast("error", "Geolocation is not supported by your browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { longitude, latitude } = pos.coords;
        setUserLocation([longitude, latitude]);
        setCenter([longitude, latitude]);
        setZoom(12);
        if (onRecenter) onRecenter();
        addToast("success", "Located successfully!");
      },
      (err) => {
        addToast("error", `Failed to locate you: ${err.message}`);
      }
    );
  };

  return (
    <div className="flex flex-col gap-2 p-2 rounded-lg bg-cream dark:bg-charcoal border border-charcoal/10 dark:border-cream/10 shadow-lg glass-panel pointer-events-auto w-10">
      {/* Zoom In */}
      <button
        type="button"
        onClick={handleZoomIn}
        title="Zoom In"
        className="h-6 w-6 flex items-center justify-center rounded text-charcoal/70 dark:text-cream/70 hover:bg-charcoal/5 dark:hover:bg-cream/5 hover:text-charcoal dark:hover:text-cream font-bold text-lg"
      >
        +
      </button>

      {/* Zoom Out */}
      <button
        type="button"
        onClick={handleZoomOut}
        title="Zoom Out"
        className="h-6 w-6 flex items-center justify-center rounded text-charcoal/70 dark:text-cream/70 hover:bg-charcoal/5 dark:hover:bg-cream/5 hover:text-charcoal dark:hover:text-cream font-bold text-lg border-b border-charcoal/10 dark:border-cream/10 pb-1"
      >
        −
      </button>

      {/* Locate Me */}
      <button
        type="button"
        onClick={handleLocateMe}
        title="Locate Me"
        className="h-6 w-6 flex items-center justify-center rounded text-charcoal/70 dark:text-cream/70 hover:bg-charcoal/5 dark:hover:bg-cream/5 hover:text-charcoal dark:hover:text-cream pt-1"
      >
        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
        </svg>
      </button>

      {/* Reset Map */}
      <button
        type="button"
        onClick={resetMap}
        title="Reset Map View"
        className="h-6 w-6 flex items-center justify-center rounded text-charcoal/70 dark:text-cream/70 hover:bg-charcoal/5 dark:hover:bg-cream/5 hover:text-charcoal dark:hover:text-cream"
      >
        <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 8H17" />
        </svg>
      </button>
    </div>
  );
};
