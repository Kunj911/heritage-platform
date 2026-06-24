/**
 * AI Service — Frontend API layer for all AI endpoints
 */

import { API_BASE_URL } from "@/lib/config";

export interface AIJob {
  id: string;
  job_type: string;
  status: string;
  entity_id: string | null;
  entity_type: string | null;
  retry_count: number;
  duration_ms: number | null;
  error_message: string | null;
  created_at: string;
}

export interface AIResult {
  id: string;
  job_id: string;
  result_type: string;
  confidence_score: number | null;
  review_status: "review_pending" | "approved" | "rejected";
  reviewed_by: string | null;
  reviewer_notes: string | null;
  reviewed_at: string | null;
  version: number;
  is_latest: boolean;
  result_payload: Record<string, unknown>;
  created_at: string;
}

export interface TranscriptionResponse {
  job_id: string;
  transcription_id: string;
  status: string;
  review_status: string;
  message: string;
}

export interface TranslationResponse {
  job_id: string;
  translation_id: string;
  translated_text: string;
  confidence_score: number;
  low_confidence_flagged: boolean;
  review_status: string;
}

export interface ClassificationResponse {
  job_id: string;
  classification_id: string;
  predicted_heritage_type: string | null;
  predicted_era: string | null;
  predicted_category: string | null;
  predicted_region: string | null;
  predicted_language: string | null;
  predicted_preservation_status: string | null;
  confidence_score: number;
  suggested_tags: string[];
  review_status: string;
  human_review_required: boolean;
}

export interface DuplicateMatch {
  asset_id: string;
  title: string;
  similarity_score: number;
  similarity_type: string;
}

export interface DuplicateDetectionResponse {
  job_id: string;
  contribution_id: string;
  has_duplicates: boolean;
  threshold: number;
  matches: DuplicateMatch[];
  review_status: string;
  human_review_required: boolean;
}

export interface RecommendationItem {
  asset_id: string;
  title: string;
  score: number;
  geo_score: number;
  affinity_score: number;
  era_score: number;
  distance_km: number | null;
  reason: string;
}

export interface RecommendationResponse {
  source_asset_id: string;
  recommendations: RecommendationItem[];
  total: number;
}

export interface KnowledgeGraphNode {
  id: string;
  node_type: string;
  entity_id: string;
  entity_type: string;
  label: string;
  properties: Record<string, unknown>;
  created_at: string;
}

export interface KnowledgeGraphEdge {
  id: string;
  source_node_id: string;
  target_node_id: string;
  relationship_type: string;
  weight: number;
  properties: Record<string, unknown>;
  created_at: string;
}

// ---------------------------------------------------------------------------
// API Functions
// ---------------------------------------------------------------------------

async function authFetch(
  url: string,
  options?: RequestInit
): Promise<Response> {
  const token =
    typeof window !== "undefined"
      ? localStorage.getItem("access_token")
      : null;
  return fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options?.headers || {}),
    },
  });
}

export const aiService = {
  // Transcription
  transcribe: async (
    mediaAssetId: string,
    audioUrl: string,
    languageHint?: string
  ): Promise<TranscriptionResponse> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/transcribe`, {
      method: "POST",
      body: JSON.stringify({
        media_asset_id: mediaAssetId,
        audio_url: audioUrl,
        language_hint: languageHint,
      }),
    });
    if (!res.ok) throw new Error("Transcription request failed");
    return res.json();
  },

  // Translation
  translate: async (
    sourceText: string,
    sourceLang: string,
    targetLang: string,
    entityId?: string,
    entityType?: string,
    fieldName?: string
  ): Promise<TranslationResponse> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/translate`, {
      method: "POST",
      body: JSON.stringify({
        source_text: sourceText,
        source_language: sourceLang,
        target_language: targetLang,
        entity_id: entityId,
        entity_type: entityType,
        field_name: fieldName,
      }),
    });
    if (!res.ok) throw new Error("Translation request failed");
    return res.json();
  },

  // Classification
  classify: async (
    entityId: string,
    entityType: string,
    title: string,
    description?: string
  ): Promise<ClassificationResponse> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/classify`, {
      method: "POST",
      body: JSON.stringify({
        entity_id: entityId,
        entity_type: entityType,
        title,
        description,
      }),
    });
    if (!res.ok) throw new Error("Classification request failed");
    return res.json();
  },

  // Duplicate Detection
  detectDuplicates: async (
    contributionId: string,
    title: string,
    description?: string
  ): Promise<DuplicateDetectionResponse> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/detect-duplicates`, {
      method: "POST",
      body: JSON.stringify({
        contribution_id: contributionId,
        title,
        description,
      }),
    });
    if (!res.ok) throw new Error("Duplicate detection request failed");
    return res.json();
  },

  // Recommendations
  getRecommendations: async (
    assetId: string,
    latitude?: number,
    longitude?: number
  ): Promise<RecommendationResponse> => {
    const params = new URLSearchParams();
    if (latitude !== undefined) params.set("latitude", String(latitude));
    if (longitude !== undefined) params.set("longitude", String(longitude));
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/recommendations/${assetId}?${params.toString()}`
    );
    if (!res.ok) throw new Error("Recommendations request failed");
    return res.json();
  },

  // Job Status
  getJob: async (jobId: string): Promise<AIJob> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/jobs/${jobId}`);
    if (!res.ok) throw new Error("Failed to get AI job");
    return res.json();
  },

  listJobs: async (
    jobType?: string,
    statusFilter?: string,
    limit = 50
  ): Promise<{ jobs: AIJob[]; total: number }> => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (jobType) params.set("job_type", jobType);
    if (statusFilter) params.set("status_filter", statusFilter);
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/jobs?${params.toString()}`
    );
    if (!res.ok) throw new Error("Failed to list AI jobs");
    return res.json();
  },

  // AI Results
  getResult: async (resultId: string): Promise<AIResult> => {
    const res = await authFetch(`${API_BASE_URL}/api/v1/ai/results/${resultId}`);
    if (!res.ok) throw new Error("Failed to get AI result");
    return res.json();
  },

  // HITL Review
  reviewResult: async (
    resultId: string,
    action: "approve" | "reject" | "edit",
    reviewerNotes?: string,
    editedPayload?: Record<string, unknown>
  ): Promise<AIResult> => {
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/results/${resultId}/review`,
      {
        method: "PATCH",
        body: JSON.stringify({
          action,
          reviewer_notes: reviewerNotes,
          edited_payload: editedPayload,
        }),
      }
    );
    if (!res.ok) throw new Error("Review action failed");
    return res.json();
  },

  // Knowledge Graph
  createNode: async (
    nodeType: string,
    entityId: string,
    entityType: string,
    label: string,
    properties?: Record<string, unknown>
  ): Promise<KnowledgeGraphNode> => {
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/knowledge-graph/nodes`,
      {
        method: "POST",
        body: JSON.stringify({
          node_type: nodeType,
          entity_id: entityId,
          entity_type: entityType,
          label,
          properties,
        }),
      }
    );
    if (!res.ok) throw new Error("Failed to create knowledge graph node");
    return res.json();
  },

  createEdge: async (
    sourceNodeId: string,
    targetNodeId: string,
    relationshipType: string,
    weight = 1.0,
    properties?: Record<string, unknown>
  ): Promise<KnowledgeGraphEdge> => {
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/knowledge-graph/edges`,
      {
        method: "POST",
        body: JSON.stringify({
          source_node_id: sourceNodeId,
          target_node_id: targetNodeId,
          relationship_type: relationshipType,
          weight,
          properties,
        }),
      }
    );
    if (!res.ok) throw new Error("Failed to create knowledge graph edge");
    return res.json();
  },

  getKnowledgeGraphNeighbours: async (
    entityId: string,
    entityType = "heritage_asset",
    maxDepth = 2
  ): Promise<{
    node: KnowledgeGraphNode;
    edges: KnowledgeGraphEdge[];
    neighbours: KnowledgeGraphNode[];
  }> => {
    const params = new URLSearchParams({
      entity_type: entityType,
      max_depth: String(maxDepth),
    });
    const res = await authFetch(
      `${API_BASE_URL}/api/v1/ai/knowledge-graph/nodes/${entityId}?${params.toString()}`
    );
    if (!res.ok) throw new Error("Failed to get knowledge graph neighbours");
    return res.json();
  },
};
