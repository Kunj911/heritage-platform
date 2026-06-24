"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { familyService } from "../../../services/family";
import type {
  GovernanceDashboard,
  VerificationStats,
  ReviewQueueItem,
  PreservationTask,
  HeritageCustodian,
  DataQualityAlert,
} from "../../../types";

export default function GovernancePage() {
  const [families, setFamilies] = useState<any[]>([]);
  const [activeFamily, setActiveFamily] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [dashboard, setDashboard] = useState<GovernanceDashboard | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const familiesData = await familyService.getFamilies();
        setFamilies(familiesData);
        if (familiesData.length > 0) {
          setActiveFamily(familiesData[0]);
          const data = await familyService.getGovernanceDashboard(familiesData[0].id);
          setDashboard(data);
        }
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-64 bg-charcoal/10 rounded" />
            <div className="h-40 w-full bg-charcoal/10 rounded" />
          </div>
          <p className="text-text-secondary mt-4">Loading governance dashboard...</p>
        </div>
      </div>
    );
  }

  if (!activeFamily) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <p className="text-text-secondary">Create a family first</p>
        </div>
      </div>
    );
  }

  if (!dashboard) return null;

  const vs = dashboard.verification_stats;

  const statCards = [
    { label: "Pending Reviews", value: dashboard.pending_review_count, color: "text-blue-300" },
    { label: "Outstanding Tasks", value: dashboard.outstanding_task_count, color: "text-orange-300" },
    { label: "Active Custodians", value: dashboard.custodian_count, color: "text-green-300" },
    { label: "Duplicates Flagged", value: dashboard.duplicate_count, color: "text-purple-300" },
    { label: "Council Members", value: dashboard.council_member_count, color: "text-cyan-300" },
    { label: "Succession Plans", value: dashboard.succession_plan_count, color: "text-pink-300" },
    { label: "Data Quality Alerts", value: dashboard.data_quality_alert_count, color: "text-red-300" },
  ];

  const verificationItems = [
    { label: "Draft", value: vs.draft, color: "bg-gray-400" },
    { label: "Submitted", value: vs.submitted, color: "bg-blue-400" },
    { label: "Verified", value: vs.verified, color: "bg-green-400" },
    { label: "Historical Claim", value: vs.historical_claim, color: "bg-purple-400" },
    { label: "Archived", value: vs.archived, color: "bg-yellow-400" },
  ];

  const totalVerification = vs.total_records || verificationItems.reduce((s, i) => s + i.value, 0);

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Dashboard</Link>
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold font-display text-text">Governance Dashboard</h1>
            <p className="text-text-secondary mt-1">Family Governance & Heritage Preservation</p>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-8">
          <div className="lg:col-span-1 bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6 flex flex-col items-center justify-center">
            <div className="relative w-40 h-40 mb-4">
              <svg className="w-40 h-40 -rotate-90" viewBox="0 0 160 160">
                <circle cx="80" cy="80" r="68" fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="8" />
                <circle
                  cx="80" cy="80" r="68" fill="none" stroke="currentColor" strokeWidth="8" strokeLinecap="round"
                  strokeDasharray={`${(dashboard.governance_score / 100) * 427.26} 427.26`}
                  className="text-primary"
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-5xl font-bold font-display text-text">{dashboard.governance_score}</span>
              </div>
            </div>
            <p className="text-text-secondary text-sm font-medium">Governance Score</p>
          </div>

          <div className="lg:col-span-3 grid grid-cols-2 md:grid-cols-3 gap-4">
            {statCards.map((card) => (
              <div key={card.label} className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
                <p className={`text-2xl font-bold font-display ${card.color}`}>{card.value}</p>
                <p className="text-text-secondary text-sm mt-1">{card.label}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <h3 className="font-bold font-display text-text mb-4">Verification Status</h3>
            <div className="space-y-3">
              {verificationItems.map((item) => {
                const pct = totalVerification > 0 ? (item.value / totalVerification) * 100 : 0;
                return (
                  <div key={item.label}>
                    <div className="flex items-center justify-between text-sm mb-1">
                      <span className="text-text-secondary">{item.label}</span>
                      <span className="text-text font-medium">{item.value}</span>
                    </div>
                    <div className="w-full bg-white/5 rounded-full h-2 overflow-hidden">
                      <div className={`h-2 rounded-full transition-all ${item.color}`} style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="lg:col-span-2 bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <h3 className="font-bold font-display text-text mb-4">Pending Reviews</h3>
            {dashboard.pending_reviews.length === 0 ? (
              <p className="text-text-muted text-sm py-4 text-center">No pending reviews</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-white/10 text-text-secondary text-xs uppercase tracking-wider">
                      <th className="text-left py-2 pr-4">Submitter</th>
                      <th className="text-left py-2 pr-4">Type</th>
                      <th className="text-left py-2 pr-4">Title</th>
                      <th className="text-left py-2">Submitted</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dashboard.pending_reviews.map((review) => (
                      <tr key={review.id} className="border-b border-white/5 last:border-0">
                        <td className="py-3 pr-4 text-text">{review.submitter_name || "—"}</td>
                        <td className="py-3 pr-4 text-text-secondary capitalize">{review.content_type}</td>
                        <td className="py-3 pr-4 text-text">{review.content_title || "—"}</td>
                        <td className="py-3 text-text-secondary">{review.submitted_at ? new Date(review.submitted_at).toLocaleDateString() : "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <h3 className="font-bold font-display text-text mb-4">Outstanding Tasks</h3>
            {dashboard.outstanding_tasks.length === 0 ? (
              <p className="text-text-muted text-sm py-4 text-center">No outstanding tasks</p>
            ) : (
              <div className="space-y-3">
                {dashboard.outstanding_tasks.map((task) => (
                  <div key={task.id} className="flex items-start justify-between py-2 border-b border-white/5 last:border-0">
                    <div className="flex-1 min-w-0">
                      <p className="text-text font-medium truncate">{task.title}</p>
                      <p className="text-text-secondary text-xs capitalize">{task.task_type.replace(/_/g, " ")}</p>
                    </div>
                    <div className="flex items-center gap-2 shrink-0 ml-3">
                      <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${
                        task.priority === "high" ? "bg-red-500/20 text-red-300" :
                        task.priority === "medium" ? "bg-yellow-500/20 text-yellow-300" :
                        "bg-gray-500/20 text-gray-300"
                      }`}>{task.priority}</span>
                      <span className="text-xs text-text-secondary capitalize">{task.status}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
            <h3 className="font-bold font-display text-text mb-4">Data Quality Alerts</h3>
            {dashboard.data_quality_alerts.length === 0 ? (
              <p className="text-text-muted text-sm py-4 text-center">No data quality alerts</p>
            ) : (
              <div className="space-y-3">
                {dashboard.data_quality_alerts.map((alert) => (
                  <div key={alert.id} className="flex items-start justify-between py-2 border-b border-white/5 last:border-0">
                    <div className="flex-1 min-w-0">
                      <p className="text-text font-medium truncate">{alert.title}</p>
                      {alert.description && <p className="text-text-secondary text-xs mt-0.5 truncate">{alert.description}</p>}
                    </div>
                    <span className={`text-xs px-2 py-0.5 rounded-full capitalize shrink-0 ml-3 ${
                      alert.severity === "high" ? "bg-red-500/20 text-red-300" :
                      alert.severity === "medium" ? "bg-yellow-500/20 text-yellow-300" :
                      "bg-gray-500/20 text-gray-300"
                    }`}>{alert.severity}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-4">
          <h3 className="font-bold font-display text-text mb-4">Active Custodians</h3>
          {dashboard.active_custodians.length === 0 ? (
            <p className="text-text-muted text-sm py-4 text-center">No active custodians</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {dashboard.active_custodians.map((custodian) => (
                <div key={custodian.id} className="bg-white/5 border border-white/10 rounded-lg p-3">
                  <p className="text-text font-medium">{custodian.member_name || "Unknown Member"}</p>
                  <p className="text-text-secondary text-xs capitalize mt-1">{custodian.custodian_type.replace(/_/g, " ")}</p>
                  {custodian.branch_name && <p className="text-text-muted text-xs mt-0.5">{custodian.branch_name}</p>}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
