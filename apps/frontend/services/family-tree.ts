import { apiClient } from "../lib/api-client";

export interface PersonDTO {
  id: string;
  family_id: string;
  user_id: string | null;
  first_name: string;
  middle_name: string | null;
  last_name: string | null;
  nickname: string | null;
  gender: "male" | "female" | "other";
  date_of_birth: string | null;
  date_of_death: string | null;
  living_status: boolean;
  birth_year: number | null;
  death_year: number | null;
  birth_place: string | null;
  death_place: string | null;
  native_village: string | null;
  photo_url: string | null;
  biography: string | null;
  generation_level: number | null;
  branch_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface RelationshipDTO {
  id: string;
  parent_id: string;
  child_id: string;
  relationship_type: "biological" | "adoptive" | "step" | "guardian";
}

export interface MarriageDTO {
  id: string;
  spouse_1_id: string;
  spouse_2_id: string;
  marriage_date: string | null;
  divorce_date: string | null;
  status: "active" | "divorced" | "widowed" | "separated";
}

export interface FamilyTreeDataDTO {
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
}

export interface InferredRelationshipDTO {
  person_id: string;
  full_name: string;
  relationship_label: string;
  relationship_type: string;
  gender: "male" | "female" | "other";
  generation_level: number | null;
  photo_url: string | null;
}

export interface RelationshipResultDTO {
  relationship: string;
  relationship_type: string;
  path_length: number;
  blood_relation: boolean;
  maternal_side: boolean | null;
  generation_difference: number;
  via_spouse: boolean;
}

export interface RelationshipPathStepDTO {
  person_id: string;
  full_name: string;
  gender: string;
  relationship_to_viewer: string;
}

export interface RelationshipPathResponseDTO {
  viewer_id: string;
  target_id: string;
  target_name: string;
  target_photo_url: string | null;
  relationship_label: string;
  relationship_type: string;
  generation_difference: number;
  blood_relation: boolean;
  maternal_side: boolean | null;
  via_spouse: boolean;
  path: RelationshipPathStepDTO[];
}

export interface RelationshipFilterCategoryDTO {
  name: string;
  label: string;
  types: string[];
  persons: Array<{
    person_id: string;
    full_name: string;
    photo_url: string | null;
    relationship_label: string;
    relationship_type: string;
    gender: string;
    generation_difference: number;
    categories: string[];
  }>;
}

export interface RelationshipFiltersResponseDTO {
  relationship_filters: RelationshipFilterCategoryDTO[];
}

export interface RelationshipDrawerPersonDTO {
  id: string;
  full_name: string;
  photo_url: string | null;
  relationship_label: string;
  relationship_type: string;
  generation_difference: number;
  branch_name: string | null;
  living_status: boolean;
}

export interface RelationshipDrawerContentDTO {
  story_count: number;
  recipe_count: number;
  migration_count: number;
}

export interface RelationshipDrawerResponseDTO {
  person: RelationshipDrawerPersonDTO;
  path: RelationshipPathStepDTO[];
  content: RelationshipDrawerContentDTO;
}

export const familyTreeService = {
  getTree: (familyId: string) =>
    apiClient.get<FamilyTreeDataDTO>(`/families/${familyId}/tree`),

  getPerson: (personId: string) =>
    apiClient.get<any>(`/persons/${personId}`),

  createPerson: (familyId: string, data: any) =>
    apiClient.post<any>(`/families/${familyId}/persons`, data),

  updatePerson: (personId: string, data: any) =>
    apiClient.patch<any>(`/persons/${personId}`, data),

  deletePerson: (personId: string) =>
    apiClient.delete(`/persons/${personId}`),

  createRelationship: (data: { parent_id: string; child_id: string; relationship_type: string }) =>
    apiClient.post<any>("/relationships", data),

  createMarriage: (data: {
    spouse_1_id: string;
    spouse_2_id: string;
    marriage_date?: string;
    status?: string;
  }) => apiClient.post<any>("/marriages", data),

  inferRelationships: (familyId: string, personId: string) =>
    apiClient.get<InferredRelationshipDTO[]>(
      `/families/${familyId}/infer-relationships/${personId}`
    ),

  /** Viewer-centric: resolves viewer from JWT, returns relationships relative to viewer */
  getRelationshipsAsViewer: (familyId: string) =>
    apiClient.get<InferredRelationshipDTO[]>(
      `/families/${familyId}/relationships/viewer`
    ),

  /** Viewer-centric: get relationship from authenticated user to a specific person */
  getRelationshipToViewer: (familyId: string, targetPersonId: string) =>
    apiClient.get<InferredRelationshipDTO>(
      `/families/${familyId}/relationships/viewer/${targetPersonId}`
    ),

  getRelationshipBetween: (personAId: string, personBId: string) =>
    apiClient.get<RelationshipResultDTO>(
      `/relationships/${personAId}/${personBId}`
    ),

  /** Viewer-centric: get relationship path from viewer to target person */
  getRelationshipPath: (familyId: string, targetPersonId: string) =>
    apiClient.get<RelationshipPathResponseDTO>(
      `/families/${familyId}/relationships/viewer/${targetPersonId}/path`
    ),

  /** Viewer-centric: get available relationship filters based on viewer position */
  getRelationshipFilters: (familyId: string) =>
    apiClient.get<RelationshipFiltersResponseDTO>(
      `/families/${familyId}/relationships/viewer/filters`
    ),

  /** Viewer-centric: get full relationship drawer for a target person */
  getRelationshipDrawer: (familyId: string, targetPersonId: string) =>
    apiClient.get<RelationshipDrawerResponseDTO>(
      `/families/${familyId}/relationships/viewer/${targetPersonId}/drawer`
    ),
};

export default familyTreeService;
