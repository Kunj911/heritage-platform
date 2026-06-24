import { apiClient } from "../lib/api-client";
import { User } from "../types";

export const authService = {
  login: async (payload: any): Promise<void> => {
    return apiClient.post<void>("/auth/login", payload);
  },

  register: async (payload: any): Promise<User> => {
    return apiClient.post<User>("/auth/register", payload);
  },

  getProfile: async (): Promise<User> => {
    return apiClient.get<User>("/auth/me");
  },

  updateProfile: async (payload: any): Promise<User> => {
    return apiClient.patch<User>("/auth/profile", payload);
  },

  logout: async (): Promise<void> => {
    return apiClient.post<void>("/auth/logout");
  },

  refresh: async (): Promise<void> => {
    return apiClient.post<void>("/auth/refresh");
  },

  getRefreshStatus: async (): Promise<any> => {
    return apiClient.get<any>("/auth/refresh/status");
  }
};
