// apps/frontend/lib/api-client.test.ts

import { expect, test, vi, beforeEach } from "vitest";
import { apiClient, APIError } from "./api-client";

beforeEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});

test("GET request appends query parameters and headers correctly", async () => {
  const mockFetch = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: () => Promise.resolve({ success: true }),
  });
  global.fetch = mockFetch;

  localStorage.setItem("access_token", "test-token");
  
  const result = await apiClient.get<any>("/test", { params: { foo: "bar" } });
  
  expect(result.success).toBe(true);
  expect(mockFetch).toHaveBeenCalledTimes(1);
  
  const [url, config] = mockFetch.mock.calls[0] as [string, RequestInit];
  expect(url).toContain("/test?foo=bar");
  expect((config.headers as Record<string, string>)["Authorization"]).toBe("Bearer test-token");
});

test("throws APIError on non-ok responses", async () => {
  const mockFetch = vi.fn().mockResolvedValue({
    ok: false,
    status: 400,
    json: () => Promise.resolve({ detail: "Bad Request details" }),
  });
  global.fetch = mockFetch;

  await expect(apiClient.get("/invalid")).rejects.toThrow(APIError);
  
  try {
    await apiClient.get("/invalid");
  } catch (err: any) {
    expect(err.status).toBe(400);
    expect(err.message).toBe("Bad Request details");
  }
});
