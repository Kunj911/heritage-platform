// apps/frontend/components/map/MapLayerControl.tsx

"use client";

import React from "react";
import { useMapStore } from "../../stores/map";

export const MapLayerControl: React.FC = () => {
  const { visibleLayerTypes, toggleLayerVisibility } = useMapStore();

  const layers = [
    { id: "assets", label: "Tangible Heritage (Monuments)", icon: "🏛️" },
    { id: "intangible", label: "Intangible Traditions (Folklore)", icon: "🎭" },
    { id: "zones", label: "Archaeological Protected Zones", icon: "🛡️" },
    { id: "boundaries", label: "Administrative Boundaries", icon: "🗺️" }
  ];

  return (
    <div className="p-4 rounded-lg bg-cream dark:bg-charcoal border border-charcoal/10 dark:border-cream/10 shadow-lg glass-panel pointer-events-auto w-64 text-left space-y-3">
      <h3 className="text-sm font-bold text-primary dark:text-cream border-b border-charcoal/5 dark:border-cream/5 pb-1">
        Map Layers
      </h3>
      <ul className="space-y-2.5">
        {layers.map((layer) => {
          const isChecked = visibleLayerTypes.includes(layer.id);
          return (
            <li key={layer.id}>
              <label className="flex items-center gap-2.5 text-xs sm:text-sm text-charcoal/85 dark:text-cream/85 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={isChecked}
                  onChange={() => toggleLayerVisibility(layer.id)}
                  className="rounded border-charcoal/20 text-secondary focus:ring-secondary/50 h-4 w-4"
                />
                <span>{layer.icon}</span>
                <span className={isChecked ? "font-semibold text-primary dark:text-cream" : ""}>
                  {layer.label}
                </span>
              </label>
            </li>
          );
        })}
      </ul>
    </div>
  );
};
