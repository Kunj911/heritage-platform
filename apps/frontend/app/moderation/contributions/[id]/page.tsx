// apps/frontend/app/moderation/contributions/[id]/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useModerationStore } from "../../../../stores/moderation";
import { useReviewStore } from "../../../../stores/review";
import { useVerificationStore } from "../../../../stores/verification";
import { useAuthStore } from "../../../../stores/auth";
import { Button } from "../../../../components/ui/Button";
import { Badge } from "../../../../components/ui/Badge";
import { DiffViewer } from "../../../../components/dashboard/DiffViewer";
import { useUIStore } from "../../../../stores/ui";
import { useRouter } from "next/navigation";
import Link from "next/link";

export default function ContributionReviewPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const addToast = useUIStore(state => state.addToast);
  const { user } = useAuthStore();
  const { activeContribution, fetchActiveContributionDetail, approveContribution, rejectContribution, requestChanges, publishContribution, archiveContribution, isLoading: modLoading } = useModerationStore();
  const { reviews, fetchReviews, submitReview } = useReviewStore();
  const { verifications, fetchVerifications, submitVerification, requestEvidence } = useVerificationStore();

  const [activeTab, setActiveTab] = useState<"diff" | "media" | "timeline">("diff");

  // Form states
  const [internalNotes, setInternalNotes] = useState("");
  const [confidenceScore, setConfidenceScore] = useState(5.5);
  const [verificationType, setVerificationType] = useState<"historical_accuracy" | "location_accuracy" | "cultural_accuracy" | "media_authenticity" | "source_validation">("historical_accuracy");
  const [verificationNotes, setVerificationNotes] = useState("");

  const contributionId = params.id;

  useEffect(() => {
    fetchActiveContributionDetail(contributionId);
    fetchReviews(contributionId);
    fetchVerifications(contributionId);
  }, [contributionId, fetchActiveContributionDetail, fetchReviews, fetchVerifications]);

  if (modLoading || !activeContribution) {
    return (
      <div className="flex-1 flex items-center justify-center p-6 bg-cream dark:bg-charcoal">
        <div className="text-center space-y-4">
          <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary mx-auto"></div>
          <p className="text-sm font-semibold text-charcoal/60 dark:text-cream/60">Loading workspace...</p>
        </div>
      </div>
    );
  }

  // Parse user roles
  const userRoles: string[] = [];
  if (user?.roles) {
    user.roles.forEach((r: any) => {
      if (typeof r === "string") {
        userRoles.push(r);
      } else if (r && typeof r === "object" && r.name) {
        userRoles.push(r.name);
      }
    });
  }

  const isResearcher = userRoles.some(r => ["Researcher", "Admin", "SuperUser"].includes(r));
  const isModerator = userRoles.some(r => ["Moderator", "Admin", "SuperUser"].includes(r));
  const isAdmin = userRoles.some(r => ["Admin", "Platform Administrator", "SuperUser"].includes(r));

  const handleApprove = async () => {
    try {
      await approveContribution(contributionId, internalNotes || "Approved by moderator");
      addToast("success", "Contribution approved successfully!");
      router.push("/moderation/queue");
    } catch (e) {
      addToast("error", "Failed to approve contribution.");
    }
  };

  const handleReject = async () => {
    try {
      await rejectContribution(contributionId, internalNotes || "Rejected by moderator");
      addToast("success", "Contribution rejected.");
      router.push("/moderation/queue");
    } catch (e) {
      addToast("error", "Failed to reject contribution.");
    }
  };

  const handleRequestChanges = async () => {
    if (!internalNotes) {
      addToast("error", "Please add internal notes specifying requested changes.");
      return;
    }
    try {
      await requestChanges(contributionId, internalNotes);
      addToast("success", "Changes requested from contributor.");
      router.push("/moderation/queue");
    } catch (e) {
      addToast("error", "Failed to request changes.");
    }
  };

  const handlePublish = async () => {
    try {
      await publishContribution(contributionId);
      addToast("success", "Asset published live to public registry!");
      router.push("/moderation/queue");
    } catch (e) {
      addToast("error", "Failed to publish contribution.");
    }
  };

  const handleArchive = async () => {
    try {
      await archiveContribution(contributionId);
      addToast("success", "Contribution archived.");
      router.push("/moderation/queue");
    } catch (e) {
      addToast("error", "Failed to archive contribution.");
    }
  };

  const handleVerify = async (status: "verified" | "rejected") => {
    if (!verificationNotes) {
      addToast("error", "Verification notes are required.");
      return;
    }
    try {
      await submitVerification(contributionId, verificationType, status, verificationNotes);
      addToast("success", `Verification check submitted as ${status}!`);
      setVerificationNotes("");
      fetchVerifications(contributionId);
    } catch (e) {
      addToast("error", "Failed to submit verification check.");
    }
  };

  const handleRequestEvidence = async () => {
    if (!verificationNotes) {
      addToast("error", "Please specify what evidence is requested in notes.");
      return;
    }
    try {
      await requestEvidence(contributionId, verificationType, verificationNotes);
      addToast("success", "Evidence request recorded.");
      setVerificationNotes("");
      fetchVerifications(contributionId);
    } catch (e) {
      addToast("error", "Failed to request evidence.");
    }
  };

  const handleReviewSubmit = async (decision: "approve" | "reject" | "changes_requested") => {
    if (!internalNotes) {
      addToast("error", "Review comments are required.");
      return;
    }
    try {
      await submitReview(contributionId, decision, internalNotes, confidenceScore);
      addToast("success", "Review comments recorded successfully!");
      setInternalNotes("");
      fetchReviews(contributionId);
    } catch (e) {
      addToast("error", "Failed to record review.");
    }
  };

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Breadcrumbs */}
      <div className="flex items-center gap-2 text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase tracking-wider">
        <Link href="/moderation" className="hover:text-secondary transition-colors">
          Governance
        </Link>
        <span>/</span>
        <Link href="/moderation/queue" className="hover:text-secondary transition-colors">
          Queue
        </Link>
        <span>/</span>
        <span className="text-charcoal dark:text-cream">Review Workspace</span>
      </div>

      {/* Title Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
              Review: {activeContribution.title}
            </h1>
            <Badge variant="primary">
              {activeContribution.status.replace("_", " ")}
            </Badge>
          </div>
          <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
            Submitted by: <span className="font-semibold">{activeContribution.payload?.contributor?.email || "contributor@fittree.org"}</span>
          </p>
        </div>
      </div>

      {/* Main Grid: Details + Sidebar Panels */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Section: Tabs and Comparisons */}
        <div className="lg:col-span-2 space-y-6">
          <div className="flex border-b border-charcoal/10 dark:border-cream/10">
            {[
              { id: "diff", label: "Side-by-Side Diff" },
              { id: "media", label: "Media Attachments" },
              { id: "timeline", label: "Timeline" }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`px-4 py-2 text-sm font-semibold border-b-2 transition-all focus:outline-none ${
                  activeTab === tab.id
                    ? "border-primary text-primary dark:text-cream font-bold"
                    : "border-transparent text-charcoal/50 dark:text-cream/50 hover:text-charcoal"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {activeTab === "diff" && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h2 className="text-lg font-bold text-primary dark:text-cream">Proposed Schema Changes</h2>
              <DiffViewer current={activeContribution.asset} proposed={activeContribution.payload} />
            </div>
          )}

          {activeTab === "media" && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h2 className="text-lg font-bold text-primary dark:text-cream">Attached Verification Documents</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {/* Mock media attachments for checking authenticity */}
                <div className="p-4 rounded border border-charcoal/10 bg-cream/40 dark:bg-charcoal/40 text-xs flex items-center justify-between">
                  <div>
                    <span className="font-bold block">monument-reference.pdf</span>
                    <span className="text-charcoal/50">Copyright: ASI India</span>
                  </div>
                  <Badge variant="accent">Ready</Badge>
                </div>
                <div className="p-4 rounded border border-charcoal/10 bg-cream/40 dark:bg-charcoal/40 text-xs flex items-center justify-between">
                  <div>
                    <span className="font-bold block">photo-exterior.jpg</span>
                    <span className="text-charcoal/50">Captured: 2026-06-05</span>
                  </div>
                  <Badge variant="accent">Ready</Badge>
                </div>
              </div>
            </div>
          )}

          {activeTab === "timeline" && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-6">
              <h2 className="text-lg font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">Governance Audit Timeline</h2>
              <div className="relative border-l border-charcoal/10 pl-6 space-y-6 text-xs sm:text-sm">
                <div className="relative">
                  <div className="absolute -left-[31px] bg-primary text-cream rounded-full h-4 w-4 border-2 border-cream flex items-center justify-center"></div>
                  <span className="font-bold block">Submission Received</span>
                  <span className="text-charcoal/50 font-mono text-[10px]">{new Date(activeContribution.created_at).toLocaleString()}</span>
                  <p className="text-charcoal/70 mt-1">Contributor proposed draft update for verification.</p>
                </div>

                <div className="relative">
                  <div className="absolute -left-[31px] bg-secondary text-cream rounded-full h-4 w-4 border-2 border-cream flex items-center justify-center"></div>
                  <span className="font-bold block">Review Assigned</span>
                  <span className="text-charcoal/50 font-mono text-[10px]">Pending Assignment</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Right Section: Action Controls, Notes, Verifications */}
        <div className="space-y-6">
          {/* 1. Researcher Accuracy Checks */}
          {isResearcher && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">
                Accuracy Verification Checks
              </h3>

              <div className="space-y-3">
                <div>
                  <label className="text-[10px] font-bold uppercase tracking-wider block mb-1">Check Category</label>
                  <select
                    value={verificationType}
                    onChange={(e) => setVerificationType(e.target.value as any)}
                    className="w-full px-3 py-1.5 text-xs border rounded bg-cream dark:bg-charcoal border-charcoal/20 text-charcoal dark:text-cream"
                  >
                    <option value="historical_accuracy">📚 Historical Accuracy</option>
                    <option value="location_accuracy">📍 Location Accuracy</option>
                    <option value="cultural_accuracy">🎭 Cultural Accuracy</option>
                    <option value="media_authenticity">🖼️ Media Authenticity</option>
                    <option value="source_validation">📎 Source Validation</option>
                  </select>
                </div>

                <div>
                  <label className="text-[10px] font-bold uppercase tracking-wider block mb-1">Verification Commentary</label>
                  <textarea
                    rows={2}
                    placeholder="Enter audit notes or bibliography citations..."
                    value={verificationNotes}
                    onChange={(e) => setVerificationNotes(e.target.value)}
                    className="w-full px-3 py-2 text-xs border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 text-charcoal dark:text-cream focus:outline-none"
                  />
                </div>

                <div className="flex gap-2">
                  <Button size="sm" variant="primary" className="flex-1 text-xs" onClick={() => handleVerify("verified")}>
                    ✓ Verify
                  </Button>
                  <Button size="sm" variant="outline" className="flex-1 text-xs text-alert border-alert/20 hover:bg-alert/5" onClick={() => handleVerify("rejected")}>
                    ✗ Fail Check
                  </Button>
                  <Button size="sm" variant="outline" className="flex-1 text-xs" onClick={handleRequestEvidence}>
                    Evidence
                  </Button>
                </div>
              </div>
            </div>
          )}

          {/* 2. Moderator Action Panel */}
          {isModerator && (
            <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4">
              <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">
                Moderation Action Center
              </h3>

              <div className="space-y-3">
                <div>
                  <label className="text-[10px] font-bold uppercase tracking-wider block mb-1">Internal Notes</label>
                  <textarea
                    rows={3}
                    placeholder="Add rationale details for approval, rejection, or changes requested..."
                    value={internalNotes}
                    onChange={(e) => setInternalNotes(e.target.value)}
                    className="w-full px-3 py-2 text-xs border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 text-charcoal dark:text-cream"
                  />
                </div>

                <div className="space-y-2">
                  <Button variant="secondary" className="w-full py-2.5 text-xs font-semibold" onClick={handleApprove}>
                    ✓ Approve Contribution
                  </Button>
                  <Button variant="outline" className="w-full py-2.5 text-xs font-semibold text-alert border-alert/20 hover:bg-alert/5" onClick={handleReject}>
                    ✗ Reject Contribution
                  </Button>
                  <Button variant="outline" className="w-full py-2.5 text-xs font-semibold" onClick={handleRequestChanges}>
                    ⏳ Request Changes
                  </Button>
                </div>
              </div>
            </div>
          )}

          {/* 3. Platform Admin Actions */}
          {isAdmin && activeContribution.status === "approved" && (
            <div className="p-6 rounded-lg border border-primary/20 bg-primary/5 space-y-4 text-left">
              <h3 className="text-base font-bold text-primary dark:text-cream border-b border-primary/10 pb-2">
                Publication Panel
              </h3>
              <p className="text-xs text-charcoal/70 dark:text-cream/70">
                This contribution is approved by moderators. Ready to push to the registry indexes.
              </p>
              <div className="flex gap-2">
                <Button variant="primary" size="sm" className="flex-1 text-xs py-2" onClick={handlePublish}>
                  🚀 Publish Now
                </Button>
                <Button variant="outline" size="sm" className="flex-1 text-xs py-2" onClick={handleArchive}>
                  Archive
                </Button>
              </div>
            </div>
          )}

          {/* 4. Active Audit Notes Logs */}
          <div className="p-6 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal glass-panel space-y-4 max-h-[300px] overflow-y-auto">
            <h3 className="text-base font-bold text-primary dark:text-cream border-b border-charcoal/5 pb-2">
              Audit Notes ({verifications.length + reviews.length})
            </h3>

            <div className="space-y-3 text-xs">
              {/* Verifications logs */}
              {verifications.map((ver) => (
                <div key={ver.id} className="p-3 rounded border border-charcoal/10 bg-cream/40 dark:bg-charcoal/40">
                  <div className="flex justify-between items-center mb-1 font-semibold text-[10px] text-charcoal/50">
                    <span>{ver.verification_type.toUpperCase().replace("_", " ")}</span>
                    <Badge variant={ver.verification_status === "verified" ? "accent" : "alert"}>{ver.verification_status}</Badge>
                  </div>
                  <p className="font-medium text-charcoal/80 dark:text-cream/80">{ver.verification_notes}</p>
                  <span className="text-[9px] text-charcoal/40 block mt-1.5">— By {ver.verifier?.email || "researcher@fittree.org"}</span>
                </div>
              ))}

              {/* Reviews logs */}
              {reviews.map((rev) => (
                <div key={rev.id} className="p-3 rounded border border-charcoal/10 bg-cream/40 dark:bg-charcoal/40">
                  <div className="flex justify-between items-center mb-1 font-semibold text-[10px] text-charcoal/50">
                    <span>Review Decision</span>
                    <Badge variant={rev.decision === "approve" ? "accent" : "alert"}>{rev.decision}</Badge>
                  </div>
                  <p className="font-medium text-charcoal/80 dark:text-cream/80">{rev.comments}</p>
                  <span className="text-[9px] text-charcoal/40 block mt-1.5">— By {rev.reviewer?.email || "reviewer@fittree.org"}</span>
                </div>
              ))}

              {verifications.length === 0 && reviews.length === 0 && (
                <div className="text-center py-6 text-charcoal/40 dark:text-cream/40 italic">
                  No verification notes or reviews logged.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
