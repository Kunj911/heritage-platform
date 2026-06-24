// apps/frontend/components/map/MapLegend.tsx

import React from "react";

export const MapLegend: React.FC = () => {
  const legendItems = [
    { label: "Monuments / Forts", color: "bg-[#66260F]" }, // Terracotta
    { label: "Performing Arts / Traditions", color: "bg-[#A07F45]" }, // Brass
    { label: "Archaeological Sites", color: "bg-[#239E5D]" }, // Emerald
    { label: "Protected Areas", border: "border-2 border-dashed border-[#C42121]", fill: "bg-[#C42121]/10" }
  ];

  return (
    <div className="p-3 rounded bg-cream/90 dark:bg-charcoal/90 border border-charcoal/10 dark:border-cream/10 shadow-md text-left text-[11px] sm:text-xs w-48 space-y-2 pointer-events-auto">
      <span className="font-bold text-charcoal/70 dark:text-cream/70 uppercase tracking-wide block">Legend</span>
      <ul className="space-y-1.5">
        {legendItems.map((item, idx) => (
          <li key={idx} className="flex items-center gap-2">
            <span
              className={`h-3 w-3 rounded ${item.color || ""} ${item.fill || ""} ${item.border || ""}`}
            />
            <span className="text-charcoal/80 dark:text-cream/80">{item.label}</span>
          </li>
        ))}
      </ul>
    </div>
  );
};
