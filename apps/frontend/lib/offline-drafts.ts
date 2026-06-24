// apps/frontend/lib/offline-drafts.ts

const DRAFT_INDEX_KEY = "bhn_offline_draft_index";
const DRAFT_PREFIX = "bhn_offline_draft_";

export type DraftType =
  | "story"
  | "recipe"
  | "photo"
  | "event"
  | "migration"
  | "archive"
  | "memory"
  | "interview"
  | "announcement"
  | "media_upload";

export interface OfflineDraft {
  id: string;
  type: DraftType;
  data: any;
  updatedAt: string;
  syncStatus?: "pending" | "syncing" | "synced" | "failed";
}

export const offlineDraftsManager = {
  saveLocalDraft: (id: string, data: any): void => {
    if (typeof window === "undefined") return;
    try {
      const draftKey = `${DRAFT_PREFIX}${id}`;
      const draft: OfflineDraft = {
        id,
        type: data.type || "story",
        data,
        updatedAt: new Date().toISOString(),
        syncStatus: "pending",
      };
      localStorage.setItem(draftKey, JSON.stringify(draft));
      const index = offlineDraftsManager.getDraftIndex();
      if (!index.includes(id)) {
        index.push(id);
        localStorage.setItem(DRAFT_INDEX_KEY, JSON.stringify(index));
      }
    } catch (e) {
      console.error("Failed to write offline draft to localStorage", e);
    }
  },

  getLocalDraft: (id: string): OfflineDraft | null => {
    if (typeof window === "undefined") return null;
    try {
      const draftKey = `${DRAFT_PREFIX}${id}`;
      const recordStr = localStorage.getItem(draftKey);
      return recordStr ? JSON.parse(recordStr) : null;
    } catch {
      return null;
    }
  },

  deleteLocalDraft: (id: string): void => {
    if (typeof window === "undefined") return;
    try {
      const draftKey = `${DRAFT_PREFIX}${id}`;
      localStorage.removeItem(draftKey);
      const index = offlineDraftsManager.getDraftIndex();
      const updatedIndex = index.filter((item) => item !== id);
      localStorage.setItem(DRAFT_INDEX_KEY, JSON.stringify(updatedIndex));
    } catch {}
  },

  getDraftIndex: (): string[] => {
    if (typeof window === "undefined") return [];
    try {
      const indexStr = localStorage.getItem(DRAFT_INDEX_KEY);
      return indexStr ? JSON.parse(indexStr) : [];
    } catch {
      return [];
    }
  },

  getSyncQueue: (): OfflineDraft[] => {
    const ids = offlineDraftsManager.getDraftIndex();
    return ids
      .map((id) => offlineDraftsManager.getLocalDraft(id))
      .filter((d): d is OfflineDraft => d !== null);
  },

  getDraftsByType: (type: DraftType): OfflineDraft[] => {
    return offlineDraftsManager.getSyncQueue().filter((d) => d.type === type);
  },

  getUnsyncedCount: (): number => {
    return offlineDraftsManager.getSyncQueue().filter((d) => d.syncStatus !== "synced").length;
  },

  markAsSynced: (id: string): void => {
    const draft = offlineDraftsManager.getLocalDraft(id);
    if (draft) {
      draft.syncStatus = "synced";
      const draftKey = `${DRAFT_PREFIX}${id}`;
      localStorage.setItem(draftKey, JSON.stringify(draft));
    }
  },

  clearAllDrafts: (): void => {
    const ids = offlineDraftsManager.getDraftIndex();
    ids.forEach((id) => {
      localStorage.removeItem(`${DRAFT_PREFIX}${id}`);
    });
    localStorage.removeItem(DRAFT_INDEX_KEY);
  },
};
