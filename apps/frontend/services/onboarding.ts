import { apiClient } from "../lib/api-client";

export interface CreateFamilyRequest {
  family_name: string;
  first_name: string;
  last_name?: string;
  gender: string;
  birth_year?: number;
  origin_culture?: string;
  primary_language?: string;
}

export interface JoinFamilyRequest {
  family_id: string;
  first_name: string;
  last_name?: string;
  gender: string;
  birth_year?: number;
  relationship_to_head?: string;
}

export interface OnboardingResult {
  family_id: string;
  person_id: string;
  member_id: string;
  family_name: string;
  verification_status?: string;
}

export interface OnboardingStatus {
  onboarding_completed: boolean;
  linked_person_id: string | null;
  active_family_id: string | null;
  active_family_name: string | null;
  person_name: string | null;
  joined_family_at: string | null;
}

interface FamilySearchResult {
  id: string;
  name: string;
  origin_culture?: string;
  primary_language?: string;
  member_count: number;
}

export const onboardingService = {
  createFamilyAndProfile: async (data: CreateFamilyRequest): Promise<OnboardingResult> => {
    return apiClient.post<OnboardingResult>("/onboarding/create-family", data);
  },

  joinFamily: async (data: JoinFamilyRequest): Promise<OnboardingResult> => {
    return apiClient.post<OnboardingResult>("/onboarding/join-family", data);
  },

  getStatus: async (): Promise<OnboardingStatus> => {
    return apiClient.get<OnboardingStatus>("/onboarding/status");
  },

  searchFamilies: async (q: string, limit: number = 10): Promise<{ results: FamilySearchResult[] }> => {
    return apiClient.get<{ results: FamilySearchResult[] }>("/onboarding/search-families", {
      params: { q, limit },
    });
  },
};
