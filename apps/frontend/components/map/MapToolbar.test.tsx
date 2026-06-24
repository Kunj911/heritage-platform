// apps/frontend/components/map/MapToolbar.test.tsx

import { expect, test, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MapToolbar } from "./MapToolbar";
import { useMapStore } from "../../stores/map";

// Mock Geolocation API
const mockGetCurrentPosition = vi.fn();
beforeEach(() => {
  vi.restoreAllMocks();
  useMapStore.getState().resetMap();
  
  Object.defineProperty(global.navigator, "geolocation", {
    value: {
      getCurrentPosition: mockGetCurrentPosition,
    },
    writable: true,
  });
});

test("renders zoom controls and reset map buttons", () => {
  render(<MapToolbar />);
  
  const zoomInBtn = screen.getByTitle(/Zoom In/i);
  expect(zoomInBtn).toBeDefined();

  const zoomOutBtn = screen.getByTitle(/Zoom Out/i);
  expect(zoomOutBtn).toBeDefined();

  const locateBtn = screen.getByTitle(/Locate Me/i);
  expect(locateBtn).toBeDefined();

  const resetBtn = screen.getByTitle(/Reset Map/i);
  expect(resetBtn).toBeDefined();
});

test("Zoom buttons change map zoom levels in state", () => {
  render(<MapToolbar />);
  
  const zoomInBtn = screen.getByTitle(/Zoom In/i);
  const initialZoom = useMapStore.getState().zoom;
  
  fireEvent.click(zoomInBtn);
  expect(useMapStore.getState().zoom).toBe(initialZoom + 1);
});

test("Locate Me triggers browser geolocation permissions", () => {
  render(<MapToolbar />);
  
  const locateBtn = screen.getByTitle(/Locate Me/i);
  fireEvent.click(locateBtn);
  
  expect(mockGetCurrentPosition).toHaveBeenCalledTimes(1);
});
