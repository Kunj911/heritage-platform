// apps/frontend/stores/review.ts

import { create } from "zustand";
import { moderationService } from "../services/moderation";

interface ReviewState {
  reviews: any[];
  isLoading: boolean;
  error: string | null;

  fetchReviews: (contribId: string) => Promise<void>;
  submitReview: (contribId: string, decision: "approve" | "reject" | "changes_requested", comments: string, confidenceScore: number) => Promise<void>;
  addReviewerNote: (contribId: string, comments: string) => Promise<void>;
}

export const useReviewStore = create<ReviewState>((set) => ({
  reviews: [],
  isLoading: false,
  error: null,

  fetchReviews: async (contribId) => {
    set({ isLoading: true, error: null });
    try {
      const data = await moderationService.getReviews(contribId);
      set({ reviews: data || [], isLoading: false });
    } catch (err: any) {
      set({ reviews: [], isLoading: false, error: err?.message || "Failed to fetch reviews" });
    }
  },

  submitReview: async (contribId, decision, comments, confidenceScore) => {
    set({ isLoading: true, error: null });
    try {
      const newReview = await moderationService.submitReview(contribId, {
        decision,
        comments,
        confidence_score: confidenceScore
      });
      set((state) => ({
        reviews: [...state.reviews, newReview],
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to submit review" });
    }
  },

  addReviewerNote: async (contribId, comments) => {
    set({ isLoading: true, error: null });
    try {
      const newReview = await moderationService.submitReview(contribId, {
        decision: "changes_requested",
        comments,
        confidence_score: 1.0
      });
      set((state) => ({
        reviews: [...state.reviews, newReview],
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to add note" });
    }
  }
}));
