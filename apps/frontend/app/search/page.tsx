// apps/frontend/app/search/page.tsx

"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { useAuthStore } from "../../stores/auth";
import { searchService } from "../../services/search";
import { useSearchStore } from "../../stores/search";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { EmptyState } from "../../components/ui/EmptyState";
import { GridSkeleton } from "../../components/ui/Skeletons";

export default function SearchPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);
  const { query, setQuery, filters, setFilters, results, executeSearch, isLoading, suggestions, fetchSuggestions } = useSearchStore();
  
  const [searchInput, setSearchInput] = useState(query);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [geoFilter, setGeoFilter] = useState({ lat: "", lon: "", radius: "50" });

  useEffect(() => {
    // Sync store query with search input on page load
    setSearchInput(query);
    executeSearch();
  }, []);

  // Fetch suggestions when searchInput changes
  useEffect(() => {
    const delayDebounce = setTimeout(() => {
      fetchSuggestions(searchInput);
    }, 300);
    return () => clearTimeout(delayDebounce);
  }, [searchInput]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setQuery(searchInput);
    setShowSuggestions(false);
    executeSearch();
  };

  const handleSuggestionClick = (suggestion: string) => {
    setSearchInput(suggestion);
    setQuery(suggestion);
    setShowSuggestions(false);
    // Wait a brief tick for state to settle then search
    setTimeout(() => executeSearch(), 50);
  };

  const applyGeoFilter = () => {
    const latNum = parseFloat(geoFilter.lat);
    const lonNum = parseFloat(geoFilter.lon);
    const radNum = parseFloat(geoFilter.radius) * 1000; // convert to meters

    if (!isNaN(latNum) && !isNaN(lonNum)) {
      setFilters({
        latitude: latNum,
        longitude: lonNum,
        radius_meters: radNum
      });
      setTimeout(() => executeSearch(), 50);
    }
  };

  const resetFilters = () => {
    setSearchInput("");
    setQuery("");
    setGeoFilter({ lat: "", lon: "", radius: "50" });
    useSearchStore.getState().clearFilters();
    setTimeout(() => executeSearch(), 50);
  };

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="flex flex-col lg:flex-row gap-8 text-left">
        {/* Left Sidebar: Filters */}
        <aside className="w-full lg:w-80 space-y-6 shrink-0">
          <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
            <div className="flex justify-between items-center pb-2 border-b border-charcoal/10 dark:border-cream/10">
              <h2 className="text-lg font-bold text-primary dark:text-cream">Search Filters</h2>
              <button onClick={resetFilters} className="text-xs font-semibold text-secondary hover:text-primary transition-colors">
                Clear All
              </button>
            </div>

            {/* Heritage Type Filter */}
            <div className="space-y-2">
              <span className="text-xs font-bold uppercase tracking-wider text-charcoal/50 dark:text-cream/50">Heritage Type</span>
              <div className="flex gap-2">
                {["all", "tangible", "intangible"].map((t) => (
                  <button
                    key={t}
                    onClick={() => {
                      setFilters({ heritage_type: t === "all" ? undefined : t });
                      executeSearch();
                    }}
                    className={`flex-1 py-2 text-xs font-semibold rounded border capitalize transition-all ${
                      (filters.heritage_type || "all") === t
                        ? "bg-primary text-cream border-primary"
                        : "border-charcoal/10 text-charcoal hover:bg-charcoal/5 dark:border-cream/10 dark:text-cream"
                    }`}
                  >
                    {t}
                  </button>
                ))}
              </div>
            </div>

            {/* Geographical Radius Proximity Filter */}
            <div className="space-y-3">
              <span className="text-xs font-bold uppercase tracking-wider text-charcoal/50 dark:text-cream/50">Proximity Search</span>
              <div className="grid grid-cols-2 gap-2">
                <Input
                  placeholder="Lat (e.g. 28.6)"
                  value={geoFilter.lat}
                  onChange={(e) => setGeoFilter({ ...geoFilter, lat: e.target.value })}
                  className="py-1 px-2.5 text-xs"
                />
                <Input
                  placeholder="Lon (e.g. 77.2)"
                  value={geoFilter.lon}
                  onChange={(e) => setGeoFilter({ ...geoFilter, lon: e.target.value })}
                  className="py-1 px-2.5 text-xs"
                />
              </div>
              <Input
                label="Radius (km)"
                placeholder="50"
                value={geoFilter.radius}
                onChange={(e) => setGeoFilter({ ...geoFilter, radius: e.target.value })}
                className="py-1 px-2.5 text-xs"
              />
              <Button onClick={applyGeoFilter} variant="secondary" className="w-full text-xs py-2">
                Apply Location
              </Button>
            </div>
          </div>
        </aside>

        {/* Right Section: Main search page */}
        <section className="flex-1 space-y-8">
          {/* Main search bar */}
          <form onSubmit={handleSearchSubmit} className="relative w-full max-w-2xl">
            <div className="relative">
              <input
                type="text"
                placeholder="Search legacy registry..."
                value={searchInput}
                onChange={(e) => {
                  setSearchInput(e.target.value);
                  setShowSuggestions(true);
                }}
                onFocus={() => setShowSuggestions(true)}
                className="w-full pl-11 pr-24 py-3.5 border rounded-md bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary transition-all"
              />
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-charcoal/40 dark:text-cream/40">
                <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </span>
              <div className="absolute right-2.5 top-1/2 -translate-y-1/2">
                <Button type="submit" size="sm">Search</Button>
              </div>
            </div>

            {/* Suggestions dropdown */}
            {showSuggestions && suggestions.length > 0 && (
              <ul className="absolute left-0 right-0 top-[calc(100%+4px)] z-30 bg-cream dark:bg-charcoal border border-charcoal/10 dark:border-cream/10 rounded-md shadow-lg py-1.5 focus:outline-none">
                {suggestions.map((s, idx) => (
                  <li key={idx}>
                    <button
                      type="button"
                      onClick={() => handleSuggestionClick(s)}
                      className="w-full text-left px-4 py-2 hover:bg-primary/10 dark:hover:bg-cream/10 text-charcoal dark:text-cream text-sm transition-colors"
                    >
                      {s}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </form>

          {/* Results section */}
          <div>
            {isLoading ? (
              <GridSkeleton count={3} />
            ) : results && results.length > 0 ? (
              <div className="space-y-4">
                <p className="text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase">
                  Showing {results.length} results
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                  {results.map((res) => (
                    <Card key={res.asset.id} asset={res.asset} href={`/heritage/${res.asset.slug}`} />
                  ))}
                </div>
              </div>
            ) : (
              <EmptyState
                title="No Matches Found"
                description="We couldn't find any heritage assets matching your keywords or filters. Try adjusting your query spelling or resetting filters."
                actionLabel="Reset Search"
                onAction={resetFilters}
              />
            )}
          </div>
        </section>
      </div>
    </main>
  );
}
