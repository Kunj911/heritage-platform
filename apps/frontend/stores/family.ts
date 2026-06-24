import { create } from "zustand";
import { familyService } from "../services/family";
import {
  Family,
  FamilyMember,
  FamilyTradition,
  FamilyStory,
  FamilyMigration,
  FamilyRecipe,
  FamilyOccupation,
} from "../types";

interface FamilyState {
  families: Family[];
  currentFamily: Family | null;
  members: FamilyMember[];
  traditions: FamilyTradition[];
  stories: FamilyStory[];
  migrations: FamilyMigration[];
  recipes: FamilyRecipe[];
  occupations: FamilyOccupation[];
  isLoading: boolean;
  error: string | null;

  fetchFamilies: () => Promise<void>;
  fetchFamily: (id: string) => Promise<void>;
  createFamily: (payload: Partial<Family>) => Promise<Family>;
  deleteFamily: (id: string) => Promise<void>;

  fetchMembers: (familyId: string) => Promise<void>;
  addMember: (familyId: string, payload: Partial<FamilyMember>) => Promise<void>;

  fetchTraditions: (familyId: string, category?: string) => Promise<void>;
  addTradition: (familyId: string, payload: Partial<FamilyTradition>) => Promise<void>;

  fetchStories: (familyId: string) => Promise<void>;
  addStory: (familyId: string, payload: Partial<FamilyStory>) => Promise<void>;

  fetchMigrations: (familyId: string) => Promise<void>;
  addMigration: (familyId: string, payload: Partial<FamilyMigration>) => Promise<void>;

  fetchRecipes: (familyId: string) => Promise<void>;
  addRecipe: (familyId: string, payload: Partial<FamilyRecipe>) => Promise<void>;

  fetchOccupations: (familyId: string) => Promise<void>;
  addOccupation: (familyId: string, payload: Partial<FamilyOccupation>) => Promise<void>;
}

export const useFamilyStore = create<FamilyState>((set) => ({
  families: [],
  currentFamily: null,
  members: [],
  traditions: [],
  stories: [],
  migrations: [],
  recipes: [],
  occupations: [],
  isLoading: false,
  error: null,

  fetchFamilies: async () => {
    set({ isLoading: true, error: null });
    try {
      const families = await familyService.getFamilies();
      set({ families, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch families", isLoading: false });
    }
  },

  fetchFamily: async (id) => {
    set({ isLoading: true, error: null });
    try {
      const currentFamily = await familyService.getFamily(id);
      set({ currentFamily, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch family", isLoading: false });
    }
  },

  createFamily: async (payload) => {
    set({ isLoading: true, error: null });
    try {
      const family = await familyService.createFamily(payload);
      set((state) => ({
        families: [...state.families, family],
        currentFamily: family,
        isLoading: false,
      }));
      return family;
    } catch (e: any) {
      set({ error: e?.message || "Failed to create family", isLoading: false });
      throw e;
    }
  },

  deleteFamily: async (id) => {
    set({ isLoading: true, error: null });
    try {
      await familyService.deleteFamily(id);
      set((state) => ({
        families: state.families.filter((f) => f.id !== id),
        currentFamily: state.currentFamily?.id === id ? null : state.currentFamily,
        isLoading: false,
      }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to delete family", isLoading: false });
    }
  },

  fetchMembers: async (familyId) => {
    set({ isLoading: true, error: null });
    try {
      const members = await familyService.getMembers(familyId);
      set({ members, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch members", isLoading: false });
    }
  },

  addMember: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const member = await familyService.addMember(familyId, payload);
      set((state) => ({ members: [...state.members, member], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add member", isLoading: false });
    }
  },

  fetchTraditions: async (familyId, category) => {
    set({ isLoading: true, error: null });
    try {
      const traditions = await familyService.getTraditions(familyId, category);
      set({ traditions, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch traditions", isLoading: false });
    }
  },

  addTradition: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const tradition = await familyService.addTradition(familyId, payload);
      set((state) => ({ traditions: [...state.traditions, tradition], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add tradition", isLoading: false });
    }
  },

  fetchStories: async (familyId) => {
    set({ isLoading: true, error: null });
    try {
      const stories = await familyService.getStories(familyId);
      set({ stories, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch stories", isLoading: false });
    }
  },

  addStory: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const story = await familyService.addStory(familyId, payload);
      set((state) => ({ stories: [...state.stories, story], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add story", isLoading: false });
    }
  },

  fetchMigrations: async (familyId) => {
    set({ isLoading: true, error: null });
    try {
      const migrations = await familyService.getMigrations(familyId);
      set({ migrations, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch migrations", isLoading: false });
    }
  },

  addMigration: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const migration = await familyService.addMigration(familyId, payload);
      set((state) => ({ migrations: [...state.migrations, migration], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add migration", isLoading: false });
    }
  },

  fetchRecipes: async (familyId) => {
    set({ isLoading: true, error: null });
    try {
      const recipes = await familyService.getRecipes(familyId);
      set({ recipes, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch recipes", isLoading: false });
    }
  },

  addRecipe: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const recipe = await familyService.addRecipe(familyId, payload);
      set((state) => ({ recipes: [...state.recipes, recipe], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add recipe", isLoading: false });
    }
  },

  fetchOccupations: async (familyId) => {
    set({ isLoading: true, error: null });
    try {
      const occupations = await familyService.getOccupations(familyId);
      set({ occupations, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || "Failed to fetch occupations", isLoading: false });
    }
  },

  addOccupation: async (familyId, payload) => {
    set({ isLoading: true, error: null });
    try {
      const occupation = await familyService.addOccupation(familyId, payload);
      set((state) => ({ occupations: [...state.occupations, occupation], isLoading: false }));
    } catch (e: any) {
      set({ error: e?.message || "Failed to add occupation", isLoading: false });
    }
  },
}));
