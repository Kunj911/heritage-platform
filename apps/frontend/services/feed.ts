import { apiClient } from "../lib/api-client";

export interface FeedItem {
  id: string;
  type: "story" | "recipe" | "photo" | "event" | "archive" | "memory" | "announcement";
  title: string;
  description?: string;
  created_at: string;
  created_by?: string;
  created_by_name?: string;
  created_by_photo?: string;
  created_by_relationship?: string;
  branch_name?: string;
  media_url?: string;
  member_tags?: string[];
  comments_count?: number;
  likes_count?: number;
}

export interface FeedResponse {
  items: FeedItem[];
  total: number;
  page: number;
  has_more: boolean;
}

export const feedService = {
  getFeed: async (params?: Record<string, any>): Promise<FeedResponse> => {
    return apiClient.get<FeedResponse>("/feed", { params });
  },
  getFeedByBranch: async (branchId: string, params?: Record<string, any>): Promise<FeedResponse> => {
    return apiClient.get<FeedResponse>(`/feed/branch/${branchId}`, { params });
  },
};
