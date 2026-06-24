import { expect, test, vi, beforeEach } from "vitest";
import { useUIStore } from "./ui";

beforeEach(() => {
  useUIStore.setState({
    theme: "light",
    toasts: [],
    isMobileMenuOpen: false,
    isFilterSidebarOpen: false,
    activeModalId: null,
  });
  localStorage.clear();
});

test("initial state has light theme and empty toasts", () => {
  const state = useUIStore.getState();
  expect(state.theme).toBe("light");
  expect(state.toasts).toEqual([]);
  expect(state.isMobileMenuOpen).toBe(false);
});

test("toggleTheme switches between light and dark", () => {
  expect(useUIStore.getState().theme).toBe("light");
  useUIStore.getState().toggleTheme();
  expect(useUIStore.getState().theme).toBe("dark");
  useUIStore.getState().toggleTheme();
  expect(useUIStore.getState().theme).toBe("light");
});

test("addToast creates a toast entry", () => {
  useUIStore.getState().addToast("success", "Test toast");
  const toasts = useUIStore.getState().toasts;
  expect(toasts).toHaveLength(1);
  expect(toasts[0].type).toBe("success");
  expect(toasts[0].message).toBe("Test toast");
});

test("removeToast removes by id", () => {
  useUIStore.getState().addToast("error", "Remove me");
  const id = useUIStore.getState().toasts[0].id;
  useUIStore.getState().removeToast(id);
  expect(useUIStore.getState().toasts).toHaveLength(0);
});

test("setMobileMenuOpen updates state", () => {
  useUIStore.getState().setMobileMenuOpen(true);
  expect(useUIStore.getState().isMobileMenuOpen).toBe(true);
  useUIStore.getState().setMobileMenuOpen(false);
  expect(useUIStore.getState().isMobileMenuOpen).toBe(false);
});

test("setActiveModal updates active modal id", () => {
  useUIStore.getState().setActiveModal("test-modal");
  expect(useUIStore.getState().activeModalId).toBe("test-modal");
  useUIStore.getState().setActiveModal(null);
  expect(useUIStore.getState().activeModalId).toBeNull();
});
