// apps/frontend/stores/draft.ts

import { create } from "zustand";
import { contributionService } from "../services/contribution";
import { offlineDraftsManager } from "../lib/offline-drafts";

interface DraftState {
  draftValues: Record<string, any>;
  autosaveStatus: "Saved" | "Saving..." | "Failed" | "Offline Backup";
  hasUnsavedChanges: boolean;
  
  startEditing: (initialValues: Record<string, any>) => void;
  updateDraftFields: (fields: Record<string, any>) => void;
  triggerAutosave: (id: string) => Promise<void>;
  recoverOfflineDraft: (id: string) => void;
  deleteLocalBackup: (id: string) => void;
}

export const useDraftStore = create<DraftState>((set, get) => ({
  draftValues: {},
  autosaveStatus: "Saved",
  hasUnsavedChanges: false,

  startEditing: (initialValues) => set({
    draftValues: initialValues,
    autosaveStatus: "Saved",
    hasUnsavedChanges: false
  }),

  updateDraftFields: (fields) => set((state) => ({
    draftValues: { ...state.draftValues, ...fields },
    hasUnsavedChanges: true
  })),

  triggerAutosave: async (id) => {
    const { draftValues } = get();
    set({ autosaveStatus: "Saving..." });
    
    // Check network status
    const isOnline = typeof navigator !== "undefined" ? navigator.onLine : true;
    
    if (!isOnline) {
      offlineDraftsManager.saveLocalDraft(id, draftValues);
      set({ autosaveStatus: "Offline Backup", hasUnsavedChanges: false });
      return;
    }

    try {
      await contributionService.updateContribution(id, draftValues as any);
      // Clean local storage backup on database save success
      offlineDraftsManager.deleteLocalDraft(id);
      set({ autosaveStatus: "Saved", hasUnsavedChanges: false });
    } catch (err) {
      // Fallback to local storage on network write failures
      offlineDraftsManager.saveLocalDraft(id, draftValues);
      set({ autosaveStatus: "Offline Backup", hasUnsavedChanges: false });
    }
  },

  recoverOfflineDraft: (id) => {
    const backup = offlineDraftsManager.getLocalDraft(id);
    if (backup) {
      set({
        draftValues: backup.data,
        autosaveStatus: "Saved",
        hasUnsavedChanges: true
      });
    }
  },

  deleteLocalBackup: (id) => {
    offlineDraftsManager.deleteLocalDraft(id);
  }
}));
