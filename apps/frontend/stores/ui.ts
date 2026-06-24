// apps/frontend/stores/ui.ts

import { create } from "zustand";

export interface Toast {
  id: string;
  type: "success" | "error" | "warning" | "info";
  message: string;
  duration?: number;
}

interface UIState {
  theme: "light" | "dark";
  toasts: Toast[];
  isMobileMenuOpen: boolean;
  isFilterSidebarOpen: boolean;
  activeModalId: string | null;
  
  toggleTheme: () => void;
  setTheme: (theme: "light" | "dark") => void;
  addToast: (type: Toast["type"], message: string, duration?: number) => void;
  removeToast: (id: string) => void;
  setMobileMenuOpen: (open: boolean) => void;
  setFilterSidebarOpen: (open: boolean) => void;
  setActiveModal: (modalId: string | null) => void;
}

export const useUIStore = create<UIState>((set) => ({
  theme: typeof window !== "undefined" && localStorage.getItem("theme") === "dark" ? "dark" : "light",
  toasts: [],
  isMobileMenuOpen: false,
  isFilterSidebarOpen: false,
  activeModalId: null,

  toggleTheme: () => set((state) => {
    const nextTheme = state.theme === "light" ? "dark" : "light";
    if (typeof window !== "undefined") {
      localStorage.setItem("theme", nextTheme);
      document.documentElement.classList.toggle("dark", nextTheme === "dark");
    }
    return { theme: nextTheme };
  }),

  setTheme: (theme) => set(() => {
    if (typeof window !== "undefined") {
      localStorage.setItem("theme", theme);
      document.documentElement.classList.toggle("dark", theme === "dark");
    }
    return { theme };
  }),

  addToast: (type, message, duration = 4000) => {
    const id = Math.random().toString(36).substring(2, 9);
    set((state) => ({
      toasts: [...state.toasts, { id, type, message, duration }]
    }));

    if (duration > 0) {
      setTimeout(() => {
        useUIStore.getState().removeToast(id);
      }, duration);
    }
  },

  removeToast: (id) => set((state) => ({
    toasts: state.toasts.filter((t) => t.id !== id)
  })),

  setMobileMenuOpen: (open) => set({ isMobileMenuOpen: open }),
  
  setFilterSidebarOpen: (open) => set({ isFilterSidebarOpen: open }),
  
  setActiveModal: (modalId) => set({ activeModalId: modalId })
}));
