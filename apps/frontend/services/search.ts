// apps/frontend/services/search.ts

import { apiClient } from "../lib/api-client";
import { SearchResult, AutocompleteResponse } from "../types";

export const searchService = {
  search: async (payload: any): Promise<SearchResult[]> => {
    return apiClient.post<SearchResult[]>("/search", payload);
  },

  getAutocomplete: async (q: string): Promise<AutocompleteResponse> => {
    return apiClient.get<AutocompleteResponse>("/search/autocomplete", { params: { q } });
  },

  geoSearch: async (payload: any): Promise<SearchResult[]> => {
    return apiClient.post<SearchResult[]>("/search/geo", payload);
  },

  getRelatedAssets: async (assetId: string): Promise<SearchResult[]> => {
    return apiClient.get<SearchResult[]>(`/search/related/${assetId}`);
  },

  trackClick: async (queryId: string, assetId: string): Promise<void> => {
    return apiClient.post<void>("/search/click", { query_id: queryId, asset_id: assetId });
  }
};
