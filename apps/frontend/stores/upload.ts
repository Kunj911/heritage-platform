// apps/frontend/stores/upload.ts

import { create } from "zustand";

export interface UploadItem {
  id: string;
  name: string;
  size: number;
  progress: number;
  status: "pending" | "uploading" | "success" | "failed";
  error?: string;
}

interface UploadState {
  queue: UploadItem[];
  addToQueue: (id: string, name: string, size: number) => void;
  updateProgress: (id: string, progress: number) => void;
  setSuccess: (id: string) => void;
  setFailed: (id: string, errorMsg: string) => void;
  clearQueue: () => void;
}

export const useUploadStore = create<UploadState>((set) => ({
  queue: [],

  addToQueue: (id, name, size) => set((state) => ({
    queue: [...state.queue, { id, name, size, progress: 0, status: "pending" }]
  })),

  updateProgress: (id, progress) => set((state) => ({
    queue: state.queue.map((item) =>
      item.id === id ? { ...item, progress, status: "uploading" } : item
    )
  })),

  setSuccess: (id) => set((state) => ({
    queue: state.queue.map((item) =>
      item.id === id ? { ...item, progress: 100, status: "success" } : item
    )
  })),

  setFailed: (id, errorMsg) => set((state) => ({
    queue: state.queue.map((item) =>
      item.id === id ? { ...item, status: "failed", error: errorMsg } : item
    )
  })),

  clearQueue: () => set({ queue: [] })
}));
