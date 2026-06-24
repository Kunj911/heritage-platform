// apps/frontend/stores/moderation.test.ts

import { expect, test, vi, beforeEach } from "vitest";
import { useModerationStore } from "./moderation";

// Mock API service
vi.mock("../services/moderation", () => ({
  moderationService: {
    getQueue: vi.fn().mockResolvedValue([
      { id: "1", title: "Gateway of India", status: "submitted", heritage_type: "tangible" },
      { id: "2", title: "Taj Mahal", status: "submitted", heritage_type: "tangible" }
    ]),
    approveContribution: vi.fn().mockResolvedValue({ id: "1", status: "approved" }),
    rejectContribution: vi.fn().mockResolvedValue({ id: "1", status: "rejected" }),
    requestChanges: vi.fn().mockResolvedValue({ id: "1", status: "changes_requested" }),
    publishContribution: vi.fn().mockResolvedValue({ id: "1", status: "published" }),
    archiveContribution: vi.fn().mockResolvedValue({ id: "1", status: "archived" })
  }
}));

import { moderationService } from "../services/moderation";

beforeEach(() => {
  vi.clearAllMocks();
  useModerationStore.setState({
    queue: [],
    activeContribution: null,
    isLoading: false,
    error: null,
    stats: {
      pendingReviews: 0,
      pendingVerifications: 0,
      approvedToday: 0,
      rejectedToday: 0,
      publicationsPending: 0
    }
  });
});

test("initial state checks", () => {
  const state = useModerationStore.getState();
  expect(state.queue).toEqual([]);
  expect(state.activeContribution).toBeNull();
  expect(state.isLoading).toBe(false);
  expect(state.error).toBeNull();
});

test("fetchQueue fetches and updates queue & widgets stats", async () => {
  const store = useModerationStore.getState();
  await store.fetchQueue();

  const state = useModerationStore.getState();
  expect(state.isLoading).toBe(false);
  expect(state.queue).toHaveLength(2);
  expect(state.stats.pendingReviews).toBe(2);
  expect(state.stats.pendingVerifications).toBe(2);
});

test("approveContribution updates status to approved", async () => {
  useModerationStore.setState({
    queue: [{ id: "1", title: "Gateway of India", status: "submitted" }],
    activeContribution: { id: "1", title: "Gateway of India", status: "submitted" }
  });

  const store = useModerationStore.getState();
  await store.approveContribution("1", "Approved check");

  const state = useModerationStore.getState();
  expect(state.activeContribution?.status).toBe("approved");
  expect(state.queue[0].status).toBe("approved");
  expect(moderationService.approveContribution).toHaveBeenCalledWith("1", "Approved check");
});

test("rejectContribution updates status to rejected", async () => {
  useModerationStore.setState({
    queue: [{ id: "1", title: "Gateway of India", status: "submitted" }],
    activeContribution: { id: "1", title: "Gateway of India", status: "submitted" }
  });

  const store = useModerationStore.getState();
  await store.rejectContribution("1", "Rejected check");

  const state = useModerationStore.getState();
  expect(state.activeContribution?.status).toBe("rejected");
  expect(state.queue[0].status).toBe("rejected");
  expect(moderationService.rejectContribution).toHaveBeenCalledWith("1", "Rejected check");
});

test("bulkApprove approves multiple contributions in queue", async () => {
  useModerationStore.setState({
    queue: [
      { id: "1", title: "Gateway of India", status: "submitted" },
      { id: "2", title: "Taj Mahal", status: "submitted" }
    ]
  });

  const store = useModerationStore.getState();
  await store.bulkApprove(["1", "2"], "Bulk approval");

  const state = useModerationStore.getState();
  expect(state.queue[0].status).toBe("approved");
  expect(state.queue[1].status).toBe("approved");
  expect(moderationService.approveContribution).toHaveBeenCalledTimes(2);
});
