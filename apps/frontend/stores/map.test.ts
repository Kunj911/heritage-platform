// apps/frontend/stores/map.test.ts

import { expect, test, beforeEach } from "vitest";
import { useMapStore } from "./map";

beforeEach(() => {
  useMapStore.getState().resetMap();
});

test("initializes with default center and layers", () => {
  const state = useMapStore.getState();
  expect(state.center).toEqual([77.2090, 28.6139]);
  expect(state.zoom).toBe(5);
  expect(state.visibleLayerTypes).toContain("assets");
  expect(state.visibleLayerTypes).toContain("zones");
});

test("setCenter and setZoom updates state", () => {
  const store = useMapStore.getState();
  store.setCenter([80.0, 20.0]);
  store.setZoom(10);

  const state = useMapStore.getState();
  expect(state.center).toEqual([80.0, 20.0]);
  expect(state.zoom).toBe(10);
});

test("toggleLayerVisibility toggles overlay layers correctly", () => {
  const store = useMapStore.getState();
  
  // Toggle assets off
  store.toggleLayerVisibility("assets");
  expect(useMapStore.getState().visibleLayerTypes).not.toContain("assets");
  
  // Toggle assets back on
  store.toggleLayerVisibility("assets");
  expect(useMapStore.getState().visibleLayerTypes).toContain("assets");
});

test("setFilters merges active map query options", () => {
  const store = useMapStore.getState();
  store.setFilters({ heritage_type: "tangible" });
  
  expect(useMapStore.getState().filters.heritage_type).toBe("tangible");
  
  store.setFilters({ preservation_status: "ruins" });
  expect(useMapStore.getState().filters.heritage_type).toBe("tangible");
  expect(useMapStore.getState().filters.preservation_status).toBe("ruins");
});
