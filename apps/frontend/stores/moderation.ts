// apps/frontend/stores/moderation.ts

import { create } from "zustand";
import { moderationService } from "../services/moderation";
import { contributionService } from "../services/contribution";

interface ModerationStats {
  pendingReviews: number;
  pendingVerifications: number;
  approvedToday: number;
  rejectedToday: number;
  publicationsPending: number;
}

interface ModerationState {
  queue: any[];
  activeContribution: any | null;
  stats: ModerationStats;
  isLoading: boolean;
  error: string | null;

  fetchQueue: (params?: Record<string, any>) => Promise<void>;
  fetchActiveContributionDetail: (id: string) => Promise<void>;
  assignReviewer: (id: string, reviewerId: string) => Promise<void>;
  approveContribution: (id: string, reason: string) => Promise<void>;
  rejectContribution: (id: string, reason: string) => Promise<void>;
  requestChanges: (id: string, reason: string) => Promise<void>;
  publishContribution: (id: string) => Promise<void>;
  archiveContribution: (id: string) => Promise<void>;
  
  // Bulk operations
  bulkAssign: (ids: string[], reviewerId: string) => Promise<void>;
  bulkApprove: (ids: string[], reason: string) => Promise<void>;
  bulkReject: (ids: string[], reason: string) => Promise<void>;
  bulkArchive: (ids: string[]) => Promise<void>;
}

export const useModerationStore = create<ModerationState>((set, get) => ({
  queue: [],
  activeContribution: null,
  stats: {
    pendingReviews: 0,
    pendingVerifications: 0,
    approvedToday: 0,
    rejectedToday: 0,
    publicationsPending: 0
  },
  isLoading: false,
  error: null,

  fetchQueue: async (params) => {
    set({ isLoading: true, error: null });
    try {
      const data = await moderationService.getQueue(params);
      const items = data || [];
      const pendingReviews = items.filter(c => c.status === "submitted" || c.status === "under_review").length;
      const pendingVerifications = items.filter(c => c.status === "submitted").length;
      const publicationsPending = items.filter(c => c.status === "approved").length;

      set({ 
        queue: items, 
        stats: { pendingReviews, pendingVerifications, approvedToday: 0, rejectedToday: 0, publicationsPending },
        isLoading: false 
      });
    } catch (err: any) {
      set({ error: err?.message || "Failed to fetch moderation queue", isLoading: false });
    }
  },

  fetchActiveContributionDetail: async (id) => {
    set({ isLoading: true, error: null });
    try {
      // Fetch contribution from contribution service
      const data = await contributionService.getContributionById(id);
      set({ activeContribution: data, isLoading: false });
    } catch (err: any) {
      set({ activeContribution: null, isLoading: false, error: err?.message || "Failed to fetch contribution" });
    }
  },

  assignReviewer: async (id, reviewerId) => {
    set({ isLoading: true });
    try {
      // Simulate API assign by updating status to under_review
      const updated = await moderationService.requestChanges(id, `Assigned to reviewer ${reviewerId}`);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "under_review", reviewer_id: reviewerId } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "under_review", reviewer_id: reviewerId } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ error: err?.message || "Failed to assign reviewer", isLoading: false });
    }
  },

  approveContribution: async (id, reason) => {
    set({ isLoading: true });
    try {
      await moderationService.approveContribution(id, reason);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "approved" } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "approved" } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to approve contribution" });
    }
  },

  rejectContribution: async (id, reason) => {
    set({ isLoading: true });
    try {
      await moderationService.rejectContribution(id, reason);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "rejected" } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "rejected" } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to reject contribution" });
    }
  },

  requestChanges: async (id, reason) => {
    set({ isLoading: true });
    try {
      await moderationService.requestChanges(id, reason);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "changes_requested" } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "changes_requested" } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to request changes" });
    }
  },

  publishContribution: async (id) => {
    set({ isLoading: true });
    try {
      await moderationService.publishContribution(id);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "published" } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "published" } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to publish contribution" });
    }
  },

  archiveContribution: async (id) => {
    set({ isLoading: true });
    try {
      await moderationService.archiveContribution(id);
      set((state) => ({
        queue: state.queue.map((c) => (c.id === id ? { ...c, status: "archived" } : c)),
        activeContribution: state.activeContribution?.id === id ? { ...state.activeContribution, status: "archived" } : state.activeContribution,
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to archive contribution" });
    }
  },

  // Bulk actions
  bulkAssign: async (ids, reviewerId) => {
    set({ isLoading: true });
    for (const id of ids) {
      await get().assignReviewer(id, reviewerId);
    }
    set({ isLoading: false });
  },

  bulkApprove: async (ids, reason) => {
    set({ isLoading: true });
    for (const id of ids) {
      await get().approveContribution(id, reason);
    }
    set({ isLoading: false });
  },

  bulkReject: async (ids, reason) => {
    set({ isLoading: true });
    for (const id of ids) {
      await get().rejectContribution(id, reason);
    }
    set({ isLoading: false });
  },

  bulkArchive: async (ids) => {
    set({ isLoading: true });
    for (const id of ids) {
      await get().archiveContribution(id);
    }
    set({ isLoading: false });
  }
}));
