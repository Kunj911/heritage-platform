// apps/frontend/stores/map.ts

import { create } from "zustand";

export interface MapFilters {
  heritage_type?: "tangible" | "intangible";
  category_slug?: string;
  historical_period_name?: string;
  preservation_status?: "intact" | "endangered" | "ruins" | "lost";
}

interface MapState {
  center: [number, number]; // [longitude, latitude]
  zoom: number;
  visibleLayerTypes: string[];
  selectedMarkerId: string | null;
  viewport: { north: number; south: number; east: number; west: number } | null;
  userLocation: [number, number] | null;
  filters: MapFilters;
  
  setCenter: (center: [number, number]) => void;
  setZoom: (zoom: number) => void;
  toggleLayerVisibility: (layerType: string) => void;
  setSelectedMarker: (markerId: string | null) => void;
  setViewport: (viewport: MapState["viewport"]) => void;
  setUserLocation: (loc: [number, number] | null) => void;
  setFilters: (filters: MapFilters) => void;
  clearFilters: () => void;
  resetMap: () => void;
}

export const useMapStore = create<MapState>((set) => ({
  center: [77.2090, 28.6139], // Delhi Center by default
  zoom: 5,
  visibleLayerTypes: ["assets", "zones"],
  selectedMarkerId: null,
  viewport: null,
  userLocation: null,
  filters: {},

  setCenter: (center) => set({ center }),
  setZoom: (zoom) => set({ zoom }),
  
  toggleLayerVisibility: (layerType) => set((state) => {
    const isVisible = state.visibleLayerTypes.includes(layerType);
    const updatedLayers = isVisible
      ? state.visibleLayerTypes.filter((l) => l !== layerType)
      : [...state.visibleLayerTypes, layerType];
    return { visibleLayerTypes: updatedLayers };
  }),

  setSelectedMarker: (markerId) => set({ selectedMarkerId: markerId }),
  
  setViewport: (viewport) => set({ viewport }),
  
  setUserLocation: (userLocation) => set({ userLocation }),
  
  setFilters: (updatedFilters) => set((state) => ({
    filters: { ...state.filters, ...updatedFilters }
  })),
  
  clearFilters: () => set({ filters: {} }),

  resetMap: () => set({
    center: [77.2090, 28.6139],
    zoom: 5,
    visibleLayerTypes: ["assets", "zones"],
    selectedMarkerId: null,
    viewport: null,
    userLocation: null,
    filters: {}
  })
}));
