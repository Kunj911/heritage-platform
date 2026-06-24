// apps/frontend/components/map/MapSearchBar.tsx

"use client";

import React, { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { searchService } from "../../services/search";
import { useMapStore } from "../../stores/map";
import { Input } from "../ui/Input";

export const MapSearchBar: React.FC = () => {
  const [input, setInput] = useState("");
  const [showSuggestions, setShowSuggestions] = useState(false);
  const { setCenter, setZoom } = useMapStore();

  const { data: suggestionsData } = useQuery({
    queryKey: ["mapAutocomplete", input],
    queryFn: () => searchService.getAutocomplete(input).catch(() => ({ query: input, suggestions: [] })),
    enabled: input.trim().length > 1
  });

  const suggestions = suggestionsData?.suggestions || [];

  const handleSelect = async (name: string) => {
    setInput(name);
    setShowSuggestions(false);
    
    // Query coordinate for selected suggestion
    try {
      const results = await searchService.search({ query: name });
      if (results && results.length > 0) {
        const bestMatch = results[0].asset;
        if (bestMatch.location) {
          setCenter([bestMatch.location.longitude, bestMatch.location.latitude]);
          setZoom(13);
        }
      }
    } catch (_) {}
  };

  return (
    <div className="relative w-72 pointer-events-auto text-left">
      <div className="relative">
        <input
          type="text"
          placeholder="Search location or monument..."
          value={input}
          onChange={(e) => {
            setInput(e.target.value);
            setShowSuggestions(true);
          }}
          onFocus={() => setShowSuggestions(true)}
          className="w-full pl-9 pr-4 py-2 border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream text-xs sm:text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary shadow-md"
        />
        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-charcoal/40 dark:text-cream/40">
          <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </span>
      </div>

      {showSuggestions && suggestions.length > 0 && (
        <ul className="absolute left-0 right-0 top-[calc(100%+4px)] z-50 bg-cream dark:bg-charcoal border border-charcoal/10 dark:border-cream/10 rounded shadow-lg py-1 max-h-48 overflow-y-auto">
          {suggestions.map((s, idx) => (
            <li key={idx}>
              <button
                type="button"
                onClick={() => handleSelect(s)}
                className="w-full text-left px-3 py-1.5 hover:bg-primary/10 dark:hover:bg-cream/10 text-charcoal dark:text-cream text-xs sm:text-sm transition-colors"
              >
                {s}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};
