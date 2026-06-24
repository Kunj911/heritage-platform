import { expect, test, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Toast } from "./Toast";

vi.mock("../../stores/ui", () => ({
  useUIStore: Object.assign(
    vi.fn((selector?: any) => {
      const state = { removeToast: vi.fn() };
      return selector ? selector(state) : state;
    }),
    { getState: vi.fn(), setState: vi.fn(), subscribe: vi.fn() }
  ),
}));

beforeEach(() => {
  vi.clearAllMocks();
});

test("renders success toast with message", () => {
  render(<Toast id="1" type="success" message="Operation successful" />);
  expect(screen.getByText("Operation successful")).toBeDefined();
});

test("renders error toast with message", () => {
  render(<Toast id="2" type="error" message="Something went wrong" />);
  expect(screen.getByText("Something went wrong")).toBeDefined();
});

test("renders warning toast", () => {
  render(<Toast id="3" type="warning" message="Proceed with caution" />);
  expect(screen.getByText("Proceed with caution")).toBeDefined();
});

test("renders info toast", () => {
  render(<Toast id="4" type="info" message="Did you know?" />);
  expect(screen.getByText("Did you know?")).toBeDefined();
});
