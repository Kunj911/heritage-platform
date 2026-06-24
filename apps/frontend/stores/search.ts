// apps/frontend/stores/search.ts

import { create } from "zustand";
import { SearchResult, SearchFilter } from "../types";
import { searchService } from "../services/search";

interface SearchState {
  query: string;
  filters: SearchFilter;
  results: SearchResult[];
  suggestions: string[];
  isLoading: boolean;
  error: string | null;
  setQuery: (q: string) => void;
  setFilters: (filters: SearchFilter) => void;
  clearFilters: () => void;
  executeSearch: () => Promise<void>;
  fetchSuggestions: (prefix: string) => Promise<void>;
}

export const useSearchStore = create<SearchState>((set, get) => ({
  query: "",
  filters: {},
  results: [],
  suggestions: [],
  isLoading: false,
  error: null,

  setQuery: (q) => set({ query: q }),
  
  setFilters: (updatedFilters) => 
    set((state) => ({ filters: { ...state.filters, ...updatedFilters } })),
    
  clearFilters: () => set({ filters: {} }),

  executeSearch: async () => {
    set({ isLoading: true, error: null });
    try {
      const { query, filters } = get();
      const payload = {
        query: query || undefined,
        ...filters
      };
      
      let searchResults: SearchResult[];
      if (filters.latitude && filters.longitude && filters.radius_meters) {
        searchResults = await searchService.geoSearch(payload);
      } else {
        searchResults = await searchService.search(payload);
      }
      
      set({ results: searchResults, isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Search failed", isLoading: false });
    }
  },

  fetchSuggestions: async (prefix) => {
    if (!prefix.trim()) {
      set({ suggestions: [] });
      return;
    }
    try {
      const res = await searchService.getAutocomplete(prefix);
      set({ suggestions: res.suggestions });
    } catch (_) {
      set({ suggestions: [] });
    }
  }
}));
