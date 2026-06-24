"use client";
import React, { useEffect, useState } from "react";
import { useAIStore } from "@/stores/ai";
import { aiService, type AIJob } from "@/services/ai";
import AIResultCard from "@/components/ai/AIResultCard";

type Tab =
  | "pending"
  | "classifications"
  | "transcriptions"
  | "translations"
  | "moderation"
  | "duplicates"
  | "knowledge-graph";

const TAB_CONFIG: { id: Tab; label: string; icon: string; jobType?: string }[] =
  [
    { id: "pending", label: "Pending Review", icon: "⏳" },
    { id: "classifications", label: "Classifications", icon: "🏷️", jobType: "classification" },
    { id: "transcriptions", label: "Transcriptions", icon: "🎙️", jobType: "transcription" },
    { id: "translations", label: "Translations", icon: "🌐", jobType: "translation" },
    { id: "moderation", label: "Moderation", icon: "🛡️", jobType: "moderation" },
    { id: "duplicates", label: "Duplicates", icon: "🔍", jobType: "duplicate_detection" },
    { id: "knowledge-graph", label: "Knowledge Graph", icon: "🕸️", jobType: "knowledge_graph" },
  ];

const STATUS_BADGE: Record<string, string> = {
  queued: "bg-gray-100 text-gray-700",
  processing: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
  review_pending: "bg-amber-100 text-amber-700",
  approved: "bg-emerald-100 text-emerald-700",
  rejected: "bg-red-100 text-red-700",
};

export default function AIReviewCenterPage() {
  const { jobs, pendingCount, isLoading, error, fetchJobs, fetchPendingReviews, approveResult, rejectResult, editResult } =
    useAIStore();
  const [activeTab, setActiveTab] = useState<Tab>("pending");
  const [reviewingId, setReviewingId] = useState<string | null>(null);

  useEffect(() => {
    if (activeTab === "pending") {
      fetchPendingReviews();
    } else {
      const tabConfig = TAB_CONFIG.find((t) => t.id === activeTab);
      fetchJobs(tabConfig?.jobType);
    }
  }, [activeTab]);

  const handleApprove = async (resultId: string, notes: string) => {
    setReviewingId(resultId);
    await approveResult(resultId, notes);
    setReviewingId(null);
  };

  const handleReject = async (resultId: string, notes: string) => {
    setReviewingId(resultId);
    await rejectResult(resultId, notes);
    setReviewingId(null);
  };

  const handleEdit = async (
    resultId: string,
    payload: Record<string, unknown>,
    notes: string
  ) => {
    setReviewingId(resultId);
    await editResult(resultId, payload, notes);
    setReviewingId(null);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Page Header */}
      <div className="bg-gradient-to-r from-indigo-900 via-purple-900 to-slate-900 text-white px-6 py-8">
        <div className="max-w-6xl mx-auto">
          <div className="flex items-center gap-3 mb-2">
            <span className="text-3xl">🤖</span>
            <h1 className="text-2xl font-bold">AI Review Center</h1>
            {pendingCount > 0 && (
              <span className="bg-amber-500 text-white text-sm font-bold px-2.5 py-0.5 rounded-full">
                {pendingCount} pending
              </span>
            )}
          </div>
          <p className="text-indigo-200 text-sm max-w-2xl">
            Review AI-generated results before they are applied to the Heritage
            Registry. All AI outputs require human approval — nothing is
            published automatically.
          </p>

          {/* HITL Banner */}
          <div className="mt-4 bg-white/10 border border-white/20 rounded-lg px-4 py-2 inline-flex items-center gap-2 text-sm text-indigo-100">
            <span>🛡️</span>
            <span>
              <strong>Human-in-the-Loop enforced.</strong> No AI result is
              published without your explicit approval.
            </span>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-6">
        {/* Tab Navigation */}
        <div className="flex gap-1 bg-white border border-gray-200 rounded-xl p-1 mb-6 overflow-x-auto">
          {TAB_CONFIG.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                activeTab === tab.id
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              <span>{tab.icon}</span>
              {tab.label}
              {tab.id === "pending" && pendingCount > 0 && (
                <span className="bg-amber-400 text-white text-xs rounded-full px-1.5 py-0.5 ml-1">
                  {pendingCount}
                </span>
              )}
            </button>
          ))}
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3 text-red-700 text-sm mb-4">
            {error}
          </div>
        )}

        {/* Loading */}
        {isLoading && (
          <div className="text-center py-16 text-gray-400">
            <div className="text-4xl mb-3 animate-spin">⚙️</div>
            <p>Loading AI results…</p>
          </div>
        )}

        {/* Jobs Grid */}
        {!isLoading && jobs.length === 0 && (
          <div className="text-center py-20 text-gray-400">
            <div className="text-5xl mb-4">✅</div>
            <p className="font-medium text-gray-600">No items in this queue.</p>
            <p className="text-sm mt-1">All AI results have been reviewed.</p>
          </div>
        )}

        {!isLoading && jobs.length > 0 && (
          <div className="space-y-4">
            {jobs.map((job: AIJob) => (
              <div
                key={job.id}
                className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm"
              >
                {/* Job Header */}
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">
                      {TAB_CONFIG.find((t) => t.jobType === job.job_type)?.icon || "🤖"}
                    </span>
                    <div>
                      <p className="font-semibold text-gray-900 capitalize text-sm">
                        {job.job_type.replace(/_/g, " ")}
                      </p>
                      <p className="text-xs text-gray-500">
                        Job ID: {job.id.slice(0, 8)}… ·{" "}
                        {new Date(job.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <span
                    className={`text-xs font-medium px-2 py-1 rounded-full ${
                      STATUS_BADGE[job.status] || "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {job.status.replace(/_/g, " ")}
                  </span>
                </div>

                {/* Duration */}
                {job.duration_ms && (
                  <p className="text-xs text-gray-400 mb-2">
                    Completed in {job.duration_ms}ms
                  </p>
                )}

                {/* Error */}
                {job.error_message && (
                  <div className="bg-red-50 text-red-700 text-xs rounded p-2 mb-2">
                    Error: {job.error_message}
                  </div>
                )}

                {/* Retry */}
                {job.retry_count > 0 && (
                  <p className="text-xs text-amber-600 mb-2">
                    Retried {job.retry_count} time{job.retry_count > 1 ? "s" : ""}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
