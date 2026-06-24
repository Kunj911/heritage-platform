// apps/frontend/stores/verification.ts

import { create } from "zustand";
import { moderationService, VerificationPayload } from "../services/moderation";

interface VerificationState {
  verifications: any[];
  isLoading: boolean;
  error: string | null;

  fetchVerifications: (contribId: string) => Promise<void>;
  submitVerification: (contribId: string, verificationType: VerificationPayload["verification_type"], status: "verified" | "rejected" | "pending", notes: string) => Promise<void>;
  requestEvidence: (contribId: string, verificationType: VerificationPayload["verification_type"], notes: string) => Promise<void>;
}

export const useVerificationStore = create<VerificationState>((set) => ({
  verifications: [],
  isLoading: false,
  error: null,

  fetchVerifications: async (contribId) => {
    set({ isLoading: true, error: null });
    try {
      const data = await moderationService.getVerifications(contribId);
      set({ verifications: data || [], isLoading: false });
    } catch (err: any) {
      set({ verifications: [], isLoading: false, error: err?.message || "Failed to fetch verifications" });
    }
  },

  submitVerification: async (contribId, verificationType, status, notes) => {
    set({ isLoading: true, error: null });
    try {
      const newVer = await moderationService.submitVerification(contribId, {
        verification_type: verificationType,
        verification_status: status,
        verification_notes: notes
      });
      set((state) => ({
        verifications: [...state.verifications, newVer],
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to submit verification" });
    }
  },

  requestEvidence: async (contribId, verificationType, notes) => {
    set({ isLoading: true, error: null });
    try {
      const newVer = await moderationService.submitVerification(contribId, {
        verification_type: verificationType,
        verification_status: "pending",
        verification_notes: `EVIDENCE REQUESTED: ${notes}`
      });
      set((state) => ({
        verifications: [...state.verifications, newVer],
        isLoading: false
      }));
    } catch (err: any) {
      set({ isLoading: false, error: err?.message || "Failed to request evidence" });
    }
  }
}));
