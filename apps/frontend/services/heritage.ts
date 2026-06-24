// apps/frontend/services/heritage.ts

import { apiClient } from "../lib/api-client";
import { HeritageAsset, HeritageCategory, HistoricalPeriod, MapLayer, LocationCluster } from "../types";

export const heritageService = {
  getAssets: async (params?: Record<string, any>): Promise<HeritageAsset[]> => {
    return apiClient.get<HeritageAsset[]>("/heritage-assets", { params });
  },

  getAssetBySlug: async (slug: string): Promise<HeritageAsset> => {
    return apiClient.get<HeritageAsset>(`/heritage-assets/${slug}`);
  },

  getCategories: async (): Promise<HeritageCategory[]> => {
    return apiClient.get<HeritageCategory[]>("/heritage-categories");
  },

  getHistoricalPeriods: async (): Promise<HistoricalPeriod[]> => {
    return apiClient.get<HistoricalPeriod[]>("/historical-periods");
  },

  getMapLayers: async (): Promise<MapLayer[]> => {
    return apiClient.get<MapLayer[]>("/maps/layers");
  },

  getMapClusters: async (zoom: number): Promise<LocationCluster[]> => {
    return apiClient.get<LocationCluster[]>("/maps/clusters", { params: { zoom } });
  },

  getNearbyAssets: async (lat: number, lon: number, radiusMeters: number = 50000): Promise<any[]> => {
    return apiClient.post<any[]>("/maps/radius-search", {
      latitude: lat,
      longitude: lon,
      radius_meters: radiusMeters
    });
  }
};
