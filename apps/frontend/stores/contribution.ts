// apps/frontend/stores/contribution.ts

import { create } from "zustand";
import { contributionService } from "../services/contribution";

interface ContributionState {
  contributions: any[];
  activeContribution: any | null;
  isLoading: boolean;
  error: string | null;
  
  fetchUserContributions: (params?: Record<string, any>) => Promise<void>;
  fetchContributionById: (id: string) => Promise<void>;
  submitForReview: (id: string, comment?: string) => Promise<void>;
}

export const useContributionStore = create<ContributionState>((set) => ({
  contributions: [],
  activeContribution: null,
  isLoading: false,
  error: null,

  fetchUserContributions: async (params) => {
    set({ isLoading: true, error: null });
    try {
      const data = await contributionService.getContributions(params);
      set({ contributions: data || [], isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Failed to load contributions", isLoading: false });
    }
  },

  fetchContributionById: async (id) => {
    set({ isLoading: true, error: null });
    try {
      const data = await contributionService.getContributionById(id);
      set({ activeContribution: data, isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Failed to load contribution detail", isLoading: false });
    }
  },

  submitForReview: async (id, comment) => {
    set({ isLoading: true, error: null });
    try {
      const updated = await contributionService.submitForReview(id, comment);
      set((state) => ({
        activeContribution: updated,
        contributions: state.contributions.map((c) => (c.id === id ? updated : c)),
        isLoading: false
      }));
    } catch (err: any) {
      set({ error: err?.message || "Failed to submit contribution", isLoading: false });
      throw err;
    }
  }
}));
