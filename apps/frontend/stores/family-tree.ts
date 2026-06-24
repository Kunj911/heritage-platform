import { create } from "zustand";
import {
  familyTreeService,
  FamilyTreeDataDTO,
  PersonDTO,
  RelationshipDTO,
  MarriageDTO,
  InferredRelationshipDTO,
  RelationshipPathResponseDTO,
  RelationshipFilterCategoryDTO,
  RelationshipDrawerResponseDTO,
} from "../services/family-tree";
import { getDefaultExpandedGenerations } from "../app/family/tree/utils/tree-processor";

interface FamilyTreeState {
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
  inferredRelationships: InferredRelationshipDTO[];
  relationshipLabelMap: Record<string, string>;

  isLoading: boolean;
  error: string | null;

  /** The authenticated user's person ID — permanent, never changes during session */
  viewerId: string | null;

  /** The currently clicked/tapped person for UI selection and details panel */
  selectedPersonId: string | null;

  hoveredPersonId: string | null;
  focusMode: boolean;
  showFilters: boolean;
  showExplorer: boolean;
  expandedGenerations: Set<number>;

  /** Viewer-centric relationship data */
  relationshipPath: RelationshipPathResponseDTO | null;
  relationshipFilters: RelationshipFilterCategoryDTO[];
  relationshipDrawer: RelationshipDrawerResponseDTO | null;

  fetchTree: (familyId: string) => Promise<void>;
  setSelectedPersonId: (id: string | null) => void;
  setViewerId: (id: string | null) => void;
  setHoveredPersonId: (id: string | null) => void;
  toggleFocusMode: () => void;
  toggleFilters: () => void;
  toggleExplorer: () => void;
  toggleGeneration: (level: number) => void;
  expandAllGenerations: () => void;
  collapseAllGenerations: () => void;
  /** Fetch all relationship labels relative to the viewer (permanent reference) */
  fetchRelationshipsAsViewer: (familyId: string) => Promise<void>;
  /** Fetch relationship path from viewer to a specific person */
  fetchRelationshipPath: (familyId: string, targetPersonId: string) => Promise<void>;
  /** Fetch relationship filters */
  fetchRelationshipFilters: (familyId: string) => Promise<void>;
  /** Fetch relationship drawer for a target person */
  fetchRelationshipDrawer: (familyId: string, targetPersonId: string) => Promise<void>;
  reset: () => void;
  getPersonById: (id: string) => PersonDTO | undefined;
}

const initialState = {
  persons: [] as PersonDTO[],
  relationships: [] as RelationshipDTO[],
  marriages: [] as MarriageDTO[],
  inferredRelationships: [] as InferredRelationshipDTO[],
  relationshipLabelMap: {} as Record<string, string>,
  isLoading: false,
  error: null as string | null,
  viewerId: null as string | null,
  selectedPersonId: null as string | null,
  hoveredPersonId: null as string | null,
  focusMode: false,
  showFilters: false,
  showExplorer: false,
  expandedGenerations: new Set<number>(),
  relationshipPath: null,
  relationshipFilters: [] as RelationshipFilterCategoryDTO[],
  relationshipDrawer: null,
};

export const useFamilyTreeStore = create<FamilyTreeState>((set, get) => ({
  ...initialState,

  fetchTree: async (familyId: string) => {
    set({ isLoading: true, error: null });
    try {
      const data = await familyTreeService.getTree(familyId);
      // Use existing viewerId if already resolved
      let resolvedViewerId: string | null = get().viewerId;
      if (!resolvedViewerId) {
        // Try to find the viewer by linked_person_id from the auth user
        const { useAuthStore } = await import("../stores/auth");
        const authUser = useAuthStore.getState().user;
        if (authUser?.linked_person_id) {
          const linkedPerson = data.persons.find((p) => p.id === authUser.linked_person_id);
          if (linkedPerson) resolvedViewerId = linkedPerson.id;
        }
      }
      if (!resolvedViewerId) {
        // Fallback: heuristic based on generation level
        const userPerson = data.persons.find((p) => p.generation_level === 4)
          || data.persons.find((p) => p.generation_level === 3)
          || data.persons[0];
        if (userPerson) resolvedViewerId = userPerson.id;
      }
      const defaultGens = getDefaultExpandedGenerations(resolvedViewerId, data.persons);
      set({
        persons: data.persons,
        relationships: data.relationships,
        marriages: data.marriages,
        isLoading: false,
        expandedGenerations: defaultGens,
        viewerId: resolvedViewerId,
      });
      // Fetch relationship labels relative to viewer (permanent reference)
      if (resolvedViewerId) {
        try {
          const rels = await familyTreeService.getRelationshipsAsViewer(familyId);
          const labelMap: Record<string, string> = {};
          rels.forEach((r) => { labelMap[r.person_id] = r.relationship_label; });
          set({ inferredRelationships: rels, relationshipLabelMap: labelMap });
        } catch {
          // silently fail - relationship labels are non-critical
        }
      }
    } catch (err: any) {
      set({
        isLoading: false,
        error: err.message || "Failed to fetch family tree",
      });
    }
  },

  setSelectedPersonId: (id) => set({ selectedPersonId: id, showExplorer: !!id }),
  setViewerId: (id) => set({ viewerId: id }),
  setHoveredPersonId: (id) => set({ hoveredPersonId: id }),
  toggleFocusMode: () => set((s) => ({ focusMode: !s.focusMode })),
  toggleFilters: () => set((s) => ({ showFilters: !s.showFilters })),
  toggleExplorer: () => set((s) => ({ showExplorer: !s.showExplorer })),

  toggleGeneration: (level) =>
    set((s) => {
      const next = new Set(s.expandedGenerations);
      if (next.has(level)) next.delete(level);
      else next.add(level);
      return { expandedGenerations: next };
    }),

  expandAllGenerations: () =>
    set((s) => {
      const all = new Set<number>();
      s.persons.forEach((p) => {
        if (p.generation_level !== null && p.generation_level !== undefined) {
          all.add(p.generation_level);
        }
      });
      return { expandedGenerations: all };
    }),

  collapseAllGenerations: () => set({ expandedGenerations: new Set() }),

  /** Always uses viewerId as the reference — never accepts an arbitrary personId */
  fetchRelationshipsAsViewer: async (familyId: string) => {
    try {
      const data = await familyTreeService.getRelationshipsAsViewer(familyId);
      const labelMap: Record<string, string> = {};
      data.forEach((r) => { labelMap[r.person_id] = r.relationship_label; });
      set({ inferredRelationships: data, relationshipLabelMap: labelMap });
    } catch {
      // silently fail for UI polish
    }
  },

  fetchRelationshipPath: async (familyId: string, targetPersonId: string) => {
    try {
      const data = await familyTreeService.getRelationshipPath(familyId, targetPersonId);
      set({ relationshipPath: data });
    } catch {
      set({ relationshipPath: null });
    }
  },

  fetchRelationshipFilters: async (familyId: string) => {
    try {
      const data = await familyTreeService.getRelationshipFilters(familyId);
      set({ relationshipFilters: data.relationship_filters });
    } catch {
      set({ relationshipFilters: [] });
    }
  },

  fetchRelationshipDrawer: async (familyId: string, targetPersonId: string) => {
    try {
      const data = await familyTreeService.getRelationshipDrawer(familyId, targetPersonId);
      set({ relationshipDrawer: data });
    } catch {
      set({ relationshipDrawer: null });
    }
  },

  getPersonById: (id: string) => get().persons.find((p) => p.id === id),

  reset: () => set(initialState),
}));
