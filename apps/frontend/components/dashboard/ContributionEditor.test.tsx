// apps/frontend/components/dashboard/ContributionEditor.test.tsx

import React from "react";
import { expect, test, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { ContributionEditor } from "./ContributionEditor";

// Mock Next.js navigation
const mockPush = vi.fn();
vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: mockPush
  })
}));

const mockStartEditing = vi.fn();
const mockUpdateDraftFields = vi.fn();
const mockTriggerAutosave = vi.fn().mockResolvedValue(undefined);
const mockRecoverOfflineDraft = vi.fn();
const mockSubmitForReview = vi.fn().mockResolvedValue(undefined);
const mockAddToast = vi.fn();
const mockAddToQueue = vi.fn();
const mockUpdateProgress = vi.fn();
const mockSetSuccess = vi.fn();
const mockSetFailed = vi.fn();

vi.mock("../../stores/draft", () => {
  const draftValues = {};
  const draftFn = Object.assign(
    () => ({
      draftValues,
      autosaveStatus: "Saved",
      hasUnsavedChanges: false,
      startEditing: mockStartEditing,
      updateDraftFields: mockUpdateDraftFields,
      triggerAutosave: mockTriggerAutosave,
      recoverOfflineDraft: mockRecoverOfflineDraft
    }),
    { getState: () => ({ draftValues }) }
  );
  return { useDraftStore: draftFn };
});

vi.mock("../../stores/upload", () => ({
  useUploadStore: () => ({
    queue: [],
    addToQueue: mockAddToQueue,
    updateProgress: mockUpdateProgress,
    setSuccess: mockSetSuccess,
    setFailed: mockSetFailed
  })
}));

vi.mock("../../stores/contribution", () => ({
  useContributionStore: () => ({
    submitForReview: mockSubmitForReview
  })
}));

vi.mock("../../stores/ui", () => ({
  useUIStore: (selector: any) => selector({
    addToast: mockAddToast
  })
}));

beforeEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
});

test("renders the ContributionEditor form fields", () => {
  render(<ContributionEditor id="draft-1" />);

  expect(screen.getByLabelText(/Asset Title/i)).toBeDefined();
  expect(screen.getByLabelText(/Brief Summary/i)).toBeDefined();
  expect(screen.getByText(/Detailed Context/i)).toBeDefined();
  expect(screen.getByLabelText(/Latitude/i)).toBeDefined();
  expect(screen.getByLabelText(/Longitude/i)).toBeDefined();
  expect(screen.getByLabelText(/Location Address/i)).toBeDefined();
});

test("initializes startEditing on mount", () => {
  render(<ContributionEditor id="draft-1" />);
  expect(mockStartEditing).toHaveBeenCalledOnce();
});

test("displays validation errors on empty submission", async () => {
  render(<ContributionEditor id="draft-1" />);

  const submitButton = screen.getByRole("button", { name: /Submit for Verification/i });
  fireEvent.click(submitButton);

  await waitFor(() => {
    expect(screen.getByText(/Title is required/i)).toBeDefined();
  });
});

test("detects and displays offline recovery banner", async () => {
  localStorage.setItem("bhn_offline_draft_draft-1", JSON.stringify({
    id: "draft-1",
    data: { title: "Offline Title" }
  }));

  render(<ContributionEditor id="draft-1" />);

  await waitFor(() => {
    expect(screen.getByText(/An offline auto-saved version of this draft was detected/i)).toBeDefined();
  });

  const recoverButton = screen.getByRole("button", { name: /Recover Draft/i });
  fireEvent.click(recoverButton);

  expect(mockRecoverOfflineDraft).toHaveBeenCalledWith("draft-1");
  expect(mockAddToast).toHaveBeenCalledWith("success", "Offline draft recovered successfully!");
});
