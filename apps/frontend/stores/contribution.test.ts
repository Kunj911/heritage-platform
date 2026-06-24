// apps/frontend/stores/contribution.test.ts

import { expect, test, vi, beforeEach } from "vitest";
import { useContributionStore } from "./contribution";

// Mock contributionService
vi.mock("../services/contribution", () => ({
  contributionService: {
    getContributions: vi.fn().mockResolvedValue([
      { id: "1", title: "Gateway of India", status: "draft" },
      { id: "2", title: "Taj Mahal", status: "submitted" }
    ]),
    getContributionById: vi.fn().mockResolvedValue({
      id: "1",
      title: "Gateway of India",
      status: "draft"
    }),
    submitForReview: vi.fn().mockResolvedValue({
      id: "1",
      title: "Gateway of India",
      status: "submitted"
    })
  }
}));

import { contributionService } from "../services/contribution";

beforeEach(() => {
  vi.clearAllMocks();
  useContributionStore.setState({
    contributions: [],
    activeContribution: null,
    isLoading: false,
    error: null
  });
});

test("initial state is empty and not loading", () => {
  const state = useContributionStore.getState();
  expect(state.contributions).toEqual([]);
  expect(state.activeContribution).toBeNull();
  expect(state.isLoading).toBe(false);
  expect(state.error).toBeNull();
});

test("fetchUserContributions loads contributions list", async () => {
  const store = useContributionStore.getState();
  await store.fetchUserContributions();

  const state = useContributionStore.getState();
  expect(state.isLoading).toBe(false);
  expect(state.contributions).toHaveLength(2);
  expect(state.contributions[0].title).toBe("Gateway of India");
  expect(contributionService.getContributions).toHaveBeenCalledOnce();
});

test("fetchUserContributions handles API errors gracefully", async () => {
  vi.mocked(contributionService.getContributions).mockRejectedValueOnce(new Error("API Error"));

  const store = useContributionStore.getState();
  await store.fetchUserContributions();

  const state = useContributionStore.getState();
  expect(state.isLoading).toBe(false);
  expect(state.contributions).toEqual([]);
  expect(state.error).toBe("API Error");
});

test("fetchContributionById fetches details", async () => {
  const store = useContributionStore.getState();
  await store.fetchContributionById("1");

  const state = useContributionStore.getState();
  expect(state.isLoading).toBe(false);
  expect(state.activeContribution).toBeDefined();
  expect(state.activeContribution?.id).toBe("1");
  expect(contributionService.getContributionById).toHaveBeenCalledWith("1");
});

test("submitForReview updates status in state and active contribution", async () => {
  // Set initial contribution in state
  useContributionStore.setState({
    contributions: [{ id: "1", title: "Gateway of India", status: "draft" }],
    activeContribution: { id: "1", title: "Gateway of India", status: "draft" }
  });

  const store = useContributionStore.getState();
  await store.submitForReview("1", "Please review");

  const state = useContributionStore.getState();
  expect(state.isLoading).toBe(false);
  expect(state.activeContribution?.status).toBe("submitted");
  expect(state.contributions[0].status).toBe("submitted");
  expect(contributionService.submitForReview).toHaveBeenCalledWith("1", "Please review");
});
