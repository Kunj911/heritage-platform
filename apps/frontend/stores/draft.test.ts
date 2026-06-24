// apps/frontend/stores/draft.test.ts

import { expect, test, vi, beforeEach } from "vitest";
import { useDraftStore } from "./draft";

// Mock services & managers
vi.mock("../services/contribution", () => ({
  contributionService: {
    updateContribution: vi.fn().mockResolvedValue({ id: "draft-123", title: "New Title" })
  }
}));

vi.mock("../lib/offline-drafts", () => ({
  offlineDraftsManager: {
    saveLocalDraft: vi.fn(),
    getLocalDraft: vi.fn().mockReturnValue({ id: "draft-123", data: { title: "Offline Title" } }),
    deleteLocalDraft: vi.fn(),
    getDraftIndex: vi.fn().mockReturnValue([])
  }
}));

import { contributionService } from "../services/contribution";
import { offlineDraftsManager } from "../lib/offline-drafts";

beforeEach(() => {
  vi.clearAllMocks();
  // Reset draft store state
  useDraftStore.setState({
    draftValues: {},
    autosaveStatus: "Saved",
    hasUnsavedChanges: false
  });
});

test("startEditing sets initial values and resets status", () => {
  const store = useDraftStore.getState();
  store.startEditing({ title: "My Initial Title", summary: "A brief summary" });

  const state = useDraftStore.getState();
  expect(state.draftValues).toEqual({ title: "My Initial Title", summary: "A brief summary" });
  expect(state.autosaveStatus).toBe("Saved");
  expect(state.hasUnsavedChanges).toBe(false);
});

test("updateDraftFields merges fields and sets unsaved changes", () => {
  const store = useDraftStore.getState();
  store.startEditing({ title: "Original" });
  store.updateDraftFields({ summary: "Merged Summary" });

  const state = useDraftStore.getState();
  expect(state.draftValues).toEqual({ title: "Original", summary: "Merged Summary" });
  expect(state.hasUnsavedChanges).toBe(true);
});

test("triggerAutosave updates via API when online", async () => {
  // Mock online state
  vi.stubGlobal("navigator", { onLine: true });

  const store = useDraftStore.getState();
  store.startEditing({ title: "Updated Title" });
  store.updateDraftFields({ summary: "Updated Summary" });

  await store.triggerAutosave("draft-123");

  const state = useDraftStore.getState();
  expect(contributionService.updateContribution).toHaveBeenCalledWith("draft-123", {
    title: "Updated Title",
    summary: "Updated Summary"
  });
  expect(offlineDraftsManager.deleteLocalDraft).toHaveBeenCalledWith("draft-123");
  expect(state.autosaveStatus).toBe("Saved");
  expect(state.hasUnsavedChanges).toBe(false);

  vi.unstubAllGlobals();
});

test("triggerAutosave saves to localStorage when offline", async () => {
  // Mock offline state
  vi.stubGlobal("navigator", { onLine: false });

  const store = useDraftStore.getState();
  store.startEditing({ title: "Offline Title" });

  await store.triggerAutosave("draft-123");

  const state = useDraftStore.getState();
  expect(contributionService.updateContribution).not.toHaveBeenCalled();
  expect(offlineDraftsManager.saveLocalDraft).toHaveBeenCalledWith("draft-123", {
    title: "Offline Title"
  });
  expect(state.autosaveStatus).toBe("Offline Backup");
  expect(state.hasUnsavedChanges).toBe(false);

  vi.unstubAllGlobals();
});

test("triggerAutosave saves to localStorage when API fails", async () => {
  // Mock online state but API throws error
  vi.stubGlobal("navigator", { onLine: true });
  vi.mocked(contributionService.updateContribution).mockRejectedValueOnce(new Error("Network Error"));

  const store = useDraftStore.getState();
  store.startEditing({ title: "Error Title" });

  await store.triggerAutosave("draft-123");

  const state = useDraftStore.getState();
  expect(offlineDraftsManager.saveLocalDraft).toHaveBeenCalledWith("draft-123", {
    title: "Error Title"
  });
  expect(state.autosaveStatus).toBe("Offline Backup");
  expect(state.hasUnsavedChanges).toBe(false);

  vi.unstubAllGlobals();
});

test("recoverOfflineDraft recovers local backup", () => {
  const store = useDraftStore.getState();
  store.recoverOfflineDraft("draft-123");

  const state = useDraftStore.getState();
  expect(offlineDraftsManager.getLocalDraft).toHaveBeenCalledWith("draft-123");
  expect(state.draftValues).toEqual({ title: "Offline Title" });
  expect(state.hasUnsavedChanges).toBe(true);
});

test("deleteLocalBackup deletes local storage draft", () => {
  const store = useDraftStore.getState();
  store.deleteLocalBackup("draft-123");

  expect(offlineDraftsManager.deleteLocalDraft).toHaveBeenCalledWith("draft-123");
});
