// apps/frontend/services/moderation.ts

import { apiClient } from "../lib/api-client";

export interface ReviewPayload {
  decision: "approve" | "reject" | "changes_requested";
  comments: string;
  confidence_score: number;
}

export interface VerificationPayload {
  verification_type: "historical_accuracy" | "location_accuracy" | "cultural_accuracy" | "media_authenticity" | "source_validation";
  verification_notes: string;
  verification_status: "verified" | "rejected" | "pending";
}

export const moderationService = {
  // Fetch review queue (submitted & under_review contributions)
  getQueue: async (params?: Record<string, any>): Promise<any[]> => {
    return apiClient.get<any[]>("/moderation/queue", { params });
  },

  // Fetch reviews for a specific contribution
  getReviews: async (contribId: string): Promise<any[]> => {
    return apiClient.get<any[]>("/moderation/reviews", { params: { contrib_id: contribId } });
  },

  // Fetch verifications for a specific contribution
  getVerifications: async (contribId: string): Promise<any[]> => {
    return apiClient.get<any[]>("/moderation/verifications", { params: { contrib_id: contribId } });
  },

  // Moderator actions
  approveContribution: async (id: string, reason: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/approve`, { reason });
  },

  rejectContribution: async (id: string, reason: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/reject`, { reason });
  },

  requestChanges: async (id: string, reason: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/request-changes`, { reason });
  },

  // Researcher actions
  submitReview: async (id: string, payload: ReviewPayload): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/reviews`, payload);
  },

  submitVerification: async (id: string, payload: VerificationPayload): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/verifications`, payload);
  },

  // Publication controls
  publishContribution: async (id: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/publish`);
  },

  archiveContribution: async (id: string): Promise<any> => {
    return apiClient.post<any>(`/contributions/${id}/archive`);
  },

  getAuditLogs: async (params?: Record<string, any>): Promise<any[]> => {
    return apiClient.get<any[]>("/admin/analytics/audit", { params });
  }
};
