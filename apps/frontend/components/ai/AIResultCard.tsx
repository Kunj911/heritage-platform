"use client";
import React, { useState } from "react";
import type { AIResult } from "@/services/ai";

interface AIResultCardProps {
  result: AIResult;
  onApprove?: (id: string, notes: string) => void;
  onReject?: (id: string, notes: string) => void;
  onEdit?: (id: string, payload: Record<string, unknown>, notes: string) => void;
  isLoading?: boolean;
}

const STATUS_COLORS: Record<string, string> = {
  review_pending: "bg-amber-100 text-amber-800 border-amber-300",
  approved: "bg-emerald-100 text-emerald-800 border-emerald-300",
  rejected: "bg-red-100 text-red-800 border-red-300",
};

const STATUS_LABELS: Record<string, string> = {
  review_pending: "⏳ Pending Review",
  approved: "✅ Approved",
  rejected: "❌ Rejected",
};

const TYPE_ICONS: Record<string, string> = {
  transcription: "🎙️",
  translation: "🌐",
  classification: "🏷️",
  duplicate_detection: "🔍",
  moderation: "🛡️",
  recommendation: "💡",
  enrichment: "✨",
  knowledge_graph: "🕸️",
};

export default function AIResultCard({
  result,
  onApprove,
  onReject,
  onEdit,
  isLoading = false,
}: AIResultCardProps) {
  const [notes, setNotes] = useState("");
  const [showActions, setShowActions] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [editedPayload, setEditedPayload] = useState(
    JSON.stringify(result.result_payload, null, 2)
  );

  const isPending = result.review_status === "review_pending";
  const confidencePercent = result.confidence_score
    ? Math.round(result.confidence_score * 100)
    : null;

  const handleApprove = () => {
    if (onApprove) onApprove(result.id, notes);
    setShowActions(false);
  };

  const handleReject = () => {
    if (onReject) onReject(result.id, notes);
    setShowActions(false);
  };

  const handleEdit = () => {
    try {
      const parsed = JSON.parse(editedPayload);
      if (onEdit) onEdit(result.id, parsed, notes);
      setEditMode(false);
      setShowActions(false);
    } catch {
      alert("Invalid JSON payload");
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-2xl">{TYPE_ICONS[result.result_type] || "🤖"}</span>
          <div>
            <h3 className="font-semibold text-gray-900 capitalize">
              {result.result_type.replace(/_/g, " ")}
            </h3>
            <p className="text-xs text-gray-500">
              v{result.version} · {new Date(result.created_at).toLocaleDateString()}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {confidencePercent !== null && (
            <span
              className={`text-xs font-bold px-2 py-1 rounded-full ${
                confidencePercent >= 90
                  ? "bg-green-100 text-green-700"
                  : confidencePercent >= 70
                  ? "bg-yellow-100 text-yellow-700"
                  : "bg-red-100 text-red-700"
              }`}
            >
              {confidencePercent}% confidence
            </span>
          )}
          <span
            className={`text-xs font-medium px-2 py-1 rounded-full border ${
              STATUS_COLORS[result.review_status] || "bg-gray-100"
            }`}
          >
            {STATUS_LABELS[result.review_status] || result.review_status}
          </span>
        </div>
      </div>

      {/* Payload Preview */}
      <div className="bg-gray-50 rounded-lg p-3 mb-4 max-h-40 overflow-y-auto">
        <pre className="text-xs text-gray-700 whitespace-pre-wrap font-mono">
          {JSON.stringify(result.result_payload, null, 2)}
        </pre>
      </div>

      {/* Reviewer Info */}
      {result.reviewed_by && (
        <div className="text-xs text-gray-500 mb-3">
          Reviewed: {new Date(result.reviewed_at!).toLocaleString()}
          {result.reviewer_notes && (
            <p className="text-gray-600 mt-1 italic">{`"${result.reviewer_notes}"`}</p>
          )}
        </div>
      )}

      {/* Actions — only shown when pending */}
      {isPending && (onApprove || onReject || onEdit) && (
        <div>
          {!showActions ? (
            <button
              onClick={() => setShowActions(true)}
              className="text-sm text-indigo-600 hover:text-indigo-800 font-medium"
              disabled={isLoading}
            >
              Take Action →
            </button>
          ) : (
            <div className="space-y-3 mt-2">
              {!editMode ? (
                <>
                  <textarea
                    placeholder="Reviewer notes (optional)…"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    className="w-full text-sm border border-gray-200 rounded-lg p-2 resize-none h-16 focus:ring-2 focus:ring-indigo-300 focus:outline-none"
                  />
                  <div className="flex gap-2">
                    <button
                      onClick={handleApprove}
                      disabled={isLoading}
                      className="flex-1 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium py-1.5 rounded-lg transition-colors disabled:opacity-50"
                    >
                      ✅ Approve
                    </button>
                    <button
                      onClick={() => setEditMode(true)}
                      disabled={isLoading}
                      className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium py-1.5 rounded-lg transition-colors disabled:opacity-50"
                    >
                      ✏️ Edit
                    </button>
                    <button
                      onClick={handleReject}
                      disabled={isLoading}
                      className="flex-1 bg-red-600 hover:bg-red-700 text-white text-sm font-medium py-1.5 rounded-lg transition-colors disabled:opacity-50"
                    >
                      ❌ Reject
                    </button>
                    <button
                      onClick={() => setShowActions(false)}
                      className="text-gray-500 hover:text-gray-700 text-sm px-2"
                    >
                      Cancel
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <textarea
                    value={editedPayload}
                    onChange={(e) => setEditedPayload(e.target.value)}
                    className="w-full text-xs font-mono border border-blue-300 rounded-lg p-2 resize-none h-40 focus:ring-2 focus:ring-blue-400 focus:outline-none"
                  />
                  <textarea
                    placeholder="Edit notes…"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    className="w-full text-sm border border-gray-200 rounded-lg p-2 resize-none h-12 focus:ring-2 focus:ring-indigo-300 focus:outline-none"
                  />
                  <div className="flex gap-2">
                    <button
                      onClick={handleEdit}
                      disabled={isLoading}
                      className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium py-1.5 rounded-lg transition-colors"
                    >
                      💾 Save Edit & Approve
                    </button>
                    <button
                      onClick={() => setEditMode(false)}
                      className="text-gray-500 hover:text-gray-700 text-sm px-3"
                    >
                      ← Back
                    </button>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
