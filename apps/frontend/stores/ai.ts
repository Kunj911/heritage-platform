/**
 * AI Zustand Store — manages AI jobs, pending reviews, and review actions
 */
import { create } from "zustand";
import { aiService, AIJob, AIResult } from "@/services/ai";

interface AIStore {
  // State
  jobs: AIJob[];
  pendingResults: AIResult[];
  pendingCount: number;
  isLoading: boolean;
  error: string | null;

  // Actions
  fetchJobs: (jobType?: string, statusFilter?: string) => Promise<void>;
  fetchPendingReviews: () => Promise<void>;
  approveResult: (resultId: string, notes?: string) => Promise<AIResult | null>;
  rejectResult: (resultId: string, notes?: string) => Promise<AIResult | null>;
  editResult: (
    resultId: string,
    editedPayload: Record<string, unknown>,
    notes?: string
  ) => Promise<AIResult | null>;
  clearError: () => void;
}

export const useAIStore = create<AIStore>((set, get) => ({
  jobs: [],
  pendingResults: [],
  pendingCount: 0,
  isLoading: false,
  error: null,

  fetchJobs: async (jobType?: string, statusFilter?: string) => {
    set({ isLoading: true, error: null });
    try {
      const data = await aiService.listJobs(jobType, statusFilter);
      set({ jobs: data.jobs, isLoading: false });
    } catch (err) {
      set({ error: "Failed to load AI jobs", isLoading: false });
    }
  },

  fetchPendingReviews: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await aiService.listJobs(undefined, "review_pending");
      set({
        jobs: data.jobs,
        pendingCount: data.total,
        isLoading: false,
      });
    } catch (err) {
      set({ error: "Failed to load pending reviews", isLoading: false });
    }
  },

  approveResult: async (resultId: string, notes?: string) => {
    try {
      const updated = await aiService.reviewResult(resultId, "approve", notes);
      set((state) => ({
        pendingResults: state.pendingResults.filter((r) => r.id !== resultId),
        pendingCount: Math.max(0, state.pendingCount - 1),
      }));
      return updated;
    } catch {
      set({ error: "Failed to approve AI result" });
      return null;
    }
  },

  rejectResult: async (resultId: string, notes?: string) => {
    try {
      const updated = await aiService.reviewResult(resultId, "reject", notes);
      set((state) => ({
        pendingResults: state.pendingResults.filter((r) => r.id !== resultId),
        pendingCount: Math.max(0, state.pendingCount - 1),
      }));
      return updated;
    } catch {
      set({ error: "Failed to reject AI result" });
      return null;
    }
  },

  editResult: async (
    resultId: string,
    editedPayload: Record<string, unknown>,
    notes?: string
  ) => {
    try {
      const updated = await aiService.reviewResult(
        resultId,
        "edit",
        notes,
        editedPayload
      );
      set((state) => ({
        pendingResults: state.pendingResults.filter((r) => r.id !== resultId),
        pendingCount: Math.max(0, state.pendingCount - 1),
      }));
      return updated;
    } catch {
      set({ error: "Failed to edit AI result" });
      return null;
    }
  },

  clearError: () => set({ error: null }),
}));
