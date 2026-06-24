// apps/frontend/components/map/MapFilters.tsx

"use client";

import React from "react";
import { useMapStore } from "../../stores/map";

export const MapFilters: React.FC = () => {
  const { filters, setFilters, clearFilters } = useMapStore();

  const handleTypeChange = (type: "tangible" | "intangible" | undefined) => {
    setFilters({ heritage_type: type });
  };

  const handlePeriodChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setFilters({ historical_period_name: e.target.value || undefined });
  };

  const handleStatusChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setFilters({ preservation_status: (e.target.value as any) || undefined });
  };

  return (
    <div className="p-4 rounded-lg bg-cream dark:bg-charcoal border border-charcoal/10 dark:border-cream/10 shadow-lg glass-panel pointer-events-auto w-64 text-left space-y-4">
      <div className="flex justify-between items-center pb-1 border-b border-charcoal/5 dark:border-cream/5">
        <h3 className="text-sm font-bold text-primary dark:text-cream">Filter Markers</h3>
        <button onClick={clearFilters} className="text-[10px] font-semibold text-secondary hover:text-primary transition-colors">
          Reset
        </button>
      </div>

      {/* Type */}
      <div className="space-y-1">
        <span className="text-[10px] font-bold uppercase tracking-wider text-charcoal/50 dark:text-cream/50">Heritage Type</span>
        <div className="flex gap-1.5">
          {["all", "tangible", "intangible"].map((t) => {
            const isSelected = t === "all" ? !filters.heritage_type : filters.heritage_type === t;
            return (
              <button
                key={t}
                onClick={() => handleTypeChange(t === "all" ? undefined : (t as any))}
                className={`flex-1 py-1 text-[10px] font-semibold rounded border capitalize transition-all ${
                  isSelected
                    ? "bg-primary text-cream border-primary"
                    : "border-charcoal/10 text-charcoal hover:bg-charcoal/5 dark:border-cream/10 dark:text-cream"
                }`}
              >
                {t}
              </button>
            );
          })}
        </div>
      </div>

      {/* Era */}
      <div className="space-y-1">
        <label htmlFor="map-era-select" className="text-[10px] font-bold uppercase tracking-wider text-charcoal/50 dark:text-cream/50 block">
          Historical Period
        </label>
        <select
          id="map-era-select"
          value={filters.historical_period_name || ""}
          onChange={handlePeriodChange}
          className="w-full px-2 py-1.5 text-xs border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
        >
          <option value="">All Eras</option>
          <option value="Ancient India">Ancient India</option>
          <option value="Medieval India">Medieval India</option>
          <option value="Colonial Period">Colonial Period</option>
          <option value="Modern India">Modern India</option>
        </select>
      </div>

      {/* Status */}
      <div className="space-y-1">
        <label htmlFor="map-status-select" className="text-[10px] font-bold uppercase tracking-wider text-charcoal/50 dark:text-cream/50 block">
          Preservation Status
        </label>
        <select
          id="map-status-select"
          value={filters.preservation_status || ""}
          onChange={handleStatusChange}
          className="w-full px-2 py-1.5 text-xs border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
        >
          <option value="">All Statuses</option>
          <option value="intact">Intact</option>
          <option value="endangered">Endangered</option>
          <option value="ruins">Ruins</option>
          <option value="lost">Lost</option>
        </select>
      </div>
    </div>
  );
};
