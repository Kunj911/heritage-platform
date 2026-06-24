// apps/frontend/services/contribution.ts

import { apiClient } from "../lib/api-client";

export interface ContributionPayload {
  title: string;
  summary?: string;
  description?: string;
  heritage_type: "tangible" | "intangible";
  preservation_status?: string;
  historical_context?: string;
  location_id?: string;
  historical_period_id?: string;
  category_id?: string;
  tags?: string[];
  media_ids?: string[];
}

export const contributionService = {
  getContributions: async (params?: Record<string, any>): Promise<any[]> => {
    return apiClient.get<any[]>("/contributions", { params });
  },

  createContribution: async (payload: ContributionPayload): Promise<any> => {
    return apiClient.post<any>("/contributions", payload);
  },

  getContributionById: async (id: string): Promise<any> => {
    return apiClient.get<any>(`/contributions/${id}`);
  },

  updateContribution: async (id: string, payload: Partial<ContributionPayload>): Promise<any> => {
    return apiClient.patch<any>(`/contributions/${id}`, payload);
  },

  deleteContribution: async (id: string): Promise<void> => {
    return apiClient.delete<void>(`/contributions/${id}`);
  },

  submitForReview: async (id: string, comment?: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/submit`, { comment });
  },

  getPresignedUploadUrl: async (filename: string, contentType: string): Promise<{ upload_url: string; media_id: string }> => {
    return apiClient.post<{ upload_url: string; media_id: string }>("/media/presign-upload", {
      filename,
      content_type: contentType
    });
  }
};
