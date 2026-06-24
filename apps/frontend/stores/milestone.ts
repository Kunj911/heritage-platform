import { create } from "zustand";
import { apiClient } from "../lib/api-client";

export interface MilestoneDefinition {
  id: string;
  code: string;
  name: string;
  description?: string;
  category: string;
  criteria: Record<string, any>;
  reward_badge?: string;
  icon_url?: string;
  sort_order: number;
}

export interface UserMilestone {
  id: string;
  user_id: string;
  milestone_id: string;
  achieved_at: string;
  progress_pct: number;
  milestone?: MilestoneDefinition;
}

export interface MilestoneProgress {
  action_type: string;
  count: number;
  last_updated: string;
}

export interface MilestoneProgressList {
  milestones: MilestoneDefinition[];
  achieved: UserMilestone[];
  progress: MilestoneProgress[];
  total_achieved: number;
  total_milestones: number;
}

interface MilestoneState {
  data: MilestoneProgressList | null;
  isLoading: boolean;
  error: string | null;
  fetchProgress: () => Promise<void>;
  checkMilestones: () => Promise<number>;
}

export const useMilestoneStore = create<MilestoneState>((set) => ({
  data: null,
  isLoading: false,
  error: null,

  fetchProgress: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await apiClient.get<MilestoneProgressList>("/milestones/progress");
      set({ data, isLoading: false });
    } catch (err: any) {
      set({ error: err?.message || "Failed to load milestones", isLoading: false });
    }
  },

  checkMilestones: async () => {
    try {
      const result = await apiClient.post<{ new_achievements: number; achievement_ids: string[] }>(
        "/milestones/check"
      );
      if (result.new_achievements > 0) {
        const state = useMilestoneStore.getState();
        if (state.fetchProgress) state.fetchProgress();
      }
      return result.new_achievements;
    } catch {
      return 0;
    }
  },
}));
