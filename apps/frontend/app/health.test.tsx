import { expect, test, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import Home from "./page";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
  usePathname: () => "/",
}));

vi.mock("../stores/auth", () => ({
  useAuthStore: Object.assign(
    vi.fn(() => ({
      isAuthenticated: true,
      isLoading: false,
      user: { id: "1", email: "test@test.com", first_name: "Test", is_active: true },
    })),
    { getState: vi.fn(), setState: vi.fn(), subscribe: vi.fn() }
  ),
}));

vi.mock("../services/family", () => ({
  familyService: {
    getFamilies: vi.fn().mockResolvedValue([
      { id: "1", name: "Test Family", description: "A test family", origin_culture: "Indian", primary_language: "Gujarati", cuisine_type: "Vegetarian" },
    ]),
  },
}));

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: false } },
});

test("renders home page with welcome and feature sections", async () => {
  render(
    <QueryClientProvider client={queryClient}>
      <Home />
    </QueryClientProvider>
  );

  const welcome = await screen.findByText(/Welcome/i);
  expect(welcome).toBeDefined();

  const explore = screen.getByText(/Explore Your Heritage/i);
  expect(explore).toBeDefined();

  const treeLink = screen.getByText("Family Tree");
  expect(treeLink).toBeDefined();
});
