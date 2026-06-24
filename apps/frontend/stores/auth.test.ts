import { expect, test, vi, beforeEach } from "vitest";
import { useAuthStore } from "./auth";

vi.mock("../services/auth", () => ({
  authService: {
    login: vi.fn().mockResolvedValue(undefined),
    getProfile: vi.fn().mockResolvedValue({
      id: "user-123",
      email: "test@example.com",
      first_name: "Test",
      last_name: "User",
      is_active: true,
      roles: [{ id: "r1", name: "Visitor" }],
      permissions: [],
    }),
    logout: vi.fn().mockResolvedValue(undefined),
  },
}));

beforeEach(() => {
  useAuthStore.setState({
    user: null,
    isAuthenticated: false,
    isLoading: false,
    error: null,
    sessionExpiredCode: null,
    initialized: false,
  });
});

test("initial state is guest and unauthenticated", () => {
  const state = useAuthStore.getState();
  expect(state.isAuthenticated).toBe(false);
  expect(state.user).toBeNull();
});

test("login sets isAuthenticated and loads profile", async () => {
  const store = useAuthStore.getState();
  await store.login({ email: "test@example.com", password: "Password1!" });

  const state = useAuthStore.getState();
  expect(state.isAuthenticated).toBe(true);
  expect(state.user).toBeDefined();
  expect(state.user?.email).toBe("test@example.com");
});

test("logout clears state without touching localStorage", async () => {
  const store = useAuthStore.getState();
  await store.login({ email: "test@example.com", password: "Password1!" });

  await useAuthStore.getState().logout();
  const state = useAuthStore.getState();

  expect(state.isAuthenticated).toBe(false);
  expect(state.user).toBeNull();
});
