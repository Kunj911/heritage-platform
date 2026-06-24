// apps/frontend/app/moderation/queue/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useModerationStore } from "../../../stores/moderation";
import { useAuthStore } from "../../../stores/auth";
import { Button } from "../../../components/ui/Button";
import { Badge } from "../../../components/ui/Badge";
import { Modal } from "../../../components/ui/Modal";
import Link from "next/link";

export default function ModerationQueuePage() {
  const { queue, fetchQueue, bulkAssign, bulkApprove, bulkReject, bulkArchive, isLoading } = useModerationStore();
  const { user } = useAuthStore();
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [typeFilter, setTypeFilter] = useState("all");
  const [categoryFilter, setCategoryFilter] = useState("all");

  // Modals state
  const [activeModal, setActiveModal] = useState<"assign" | "approve" | "reject" | "archive" | null>(null);
  const [modalText, setModalText] = useState("");
  const [assigneeId, setAssigneeId] = useState("");

  useEffect(() => {
    fetchQueue();
  }, [fetchQueue]);

  const toggleSelect = (id: string) => {
    setSelectedIds(prev => 
      prev.includes(id) ? prev.filter(item => item !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (selectedIds.length === filteredQueue.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(filteredQueue.map(c => c.id));
    }
  };

  // Filtering logic
  const filteredQueue = queue.filter(item => {
    const matchesSearch = item.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          (item.payload?.summary && item.payload.summary.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesStatus = statusFilter === "all" ? true : item.status === statusFilter;
    const matchesType = typeFilter === "all" ? true : item.heritage_type === typeFilter;
    return matchesSearch && matchesStatus && matchesType;
  });

  const handleBulkAssign = async () => {
    if (!assigneeId) return;
    await bulkAssign(selectedIds, assigneeId);
    setSelectedIds([]);
    setActiveModal(null);
    setAssigneeId("");
    fetchQueue();
  };

  const handleBulkApprove = async () => {
    await bulkApprove(selectedIds, modalText || "Approved in bulk operation");
    setSelectedIds([]);
    setActiveModal(null);
    setModalText("");
    fetchQueue();
  };

  const handleBulkReject = async () => {
    await bulkReject(selectedIds, modalText || "Rejected in bulk operation");
    setSelectedIds([]);
    setActiveModal(null);
    setModalText("");
    fetchQueue();
  };

  const handleBulkArchive = async () => {
    await bulkArchive(selectedIds);
    setSelectedIds([]);
    setActiveModal(null);
    fetchQueue();
  };

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 text-left flex-1">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <div className="space-y-1">
          <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
            Review Queue
          </h1>
          <p className="text-sm text-charcoal/60 dark:text-cream/60">
            Audit, verify, and resolve proposed catalog updates.
          </p>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 p-4 rounded-lg border border-charcoal/10 dark:border-cream/10 bg-cream/50 dark:bg-charcoal/50 backdrop-blur-sm">
        <div className="md:col-span-2 relative">
          <input
            type="text"
            placeholder="Search queue title, summary..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-3.5 pr-3.5 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none focus:ring-2 focus:ring-secondary/50"
          />
        </div>

        <div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="w-full px-3 py-2 text-sm border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none focus:ring-2 focus:ring-secondary/50"
          >
            <option value="all">All Statuses</option>
            <option value="submitted">Submitted</option>
            <option value="under_review">Under Review</option>
            <option value="changes_requested">Changes Requested</option>
            <option value="approved">Approved</option>
          </select>
        </div>

        <div>
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="w-full px-3 py-2 text-sm border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream focus:outline-none"
          >
            <option value="all">All Types</option>
            <option value="tangible">Tangible (Monument)</option>
            <option value="intangible">Intangible (Folklore)</option>
          </select>
        </div>
      </div>

      {/* Bulk Operations Toolbar */}
      {selectedIds.length > 0 && (
        <div className="p-4 rounded-lg bg-primary/10 border border-primary/20 flex flex-wrap justify-between items-center gap-4 animate-fade-in">
          <span className="text-xs font-bold text-primary dark:text-cream">
            {selectedIds.length} item(s) selected
          </span>
          <div className="flex flex-wrap gap-2.5">
            <Button size="sm" variant="outline" onClick={() => setActiveModal("assign")}>
              👥 Assign Reviewer
            </Button>
            <Button size="sm" variant="outline" className="text-accent border-accent/20 hover:bg-accent/10" onClick={() => setActiveModal("approve")}>
              ✓ Bulk Approve
            </Button>
            <Button size="sm" variant="outline" className="text-alert border-alert/20 hover:bg-alert/10" onClick={() => setActiveModal("reject")}>
              ✗ Bulk Reject
            </Button>
            <Button size="sm" variant="danger" onClick={() => setActiveModal("archive")}>
              📁 Bulk Archive
            </Button>
          </div>
        </div>
      )}

      {/* Queue Table */}
      {isLoading ? (
        <div className="text-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto mb-2"></div>
          <span className="text-sm text-charcoal/60 dark:text-cream/60">Fetching queue records...</span>
        </div>
      ) : filteredQueue.length > 0 ? (
        <div className="border rounded-lg overflow-x-auto border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
          <table className="w-full text-left text-sm border-collapse">
            <thead>
              <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                <th className="p-4 w-12 text-center">
                  <input
                    type="checkbox"
                    checked={selectedIds.length === filteredQueue.length && filteredQueue.length > 0}
                    onChange={toggleSelectAll}
                    aria-label="Select all contributions in queue"
                  />
                </th>
                <th className="p-4">Contribution Asset</th>
                <th className="p-4">Type</th>
                <th className="p-4">Status</th>
                <th className="p-4">Proposer</th>
                <th className="p-4">Submitted At</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
              {filteredQueue.map(item => (
                <tr key={item.id} className="hover:bg-primary/5 dark:hover:bg-cream/5 transition-colors">
                  <td className="p-4 text-center">
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleSelect(item.id)}
                      aria-label={`Select contribution ${item.title}`}
                    />
                  </td>
                  <td className="p-4">
                    <div className="font-bold text-primary dark:text-cream">{item.title}</div>
                    {item.summary && <div className="text-xs text-charcoal/50 dark:text-cream/50 mt-0.5">{item.summary}</div>}
                  </td>
                  <td className="p-4">
                    <Badge variant={item.heritage_type === "tangible" ? "primary" : "secondary"}>
                      {item.heritage_type}
                    </Badge>
                  </td>
                  <td className="p-4">
                    <Badge
                      variant={
                        item.status === "submitted"
                          ? "primary"
                          : item.status === "under_review"
                          ? "secondary"
                          : item.status === "approved"
                          ? "accent"
                          : "alert"
                      }
                    >
                      {item.status.replace("_", " ")}
                    </Badge>
                  </td>
                  <td className="p-4 text-xs font-semibold">
                    {item.payload?.contributor?.email || "contributor@fittree.org"}
                  </td>
                  <td className="p-4 text-xs font-mono text-charcoal/50 dark:text-cream/50">
                    {new Date(item.created_at).toLocaleDateString()}
                  </td>
                  <td className="p-4 text-right">
                    <Link href={`/moderation/contributions/${item.id}`}>
                      <Button variant="outline" size="sm">
                        Review Entry
                      </Button>
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="text-center py-20 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
          <span className="text-4xl block mb-2">📥</span>
          <h4 className="text-sm font-bold text-charcoal/60 dark:text-cream/60">No queued items found</h4>
          <p className="text-xs text-charcoal/40 dark:text-cream/40 mt-1">
            Try adjusting your search queries or filter statuses.
          </p>
        </div>
      )}

      {/* Confirmation Modals for Bulk Operations */}
      <Modal isOpen={activeModal === "assign"} onClose={() => setActiveModal(null)} title="Bulk Assign Reviewer">
        <div className="space-y-4">
          <p className="text-xs text-charcoal/60">Assign the {selectedIds.length} selected items to a specific Researcher/Verifier.</p>
          <div>
            <label className="text-xs font-bold uppercase tracking-wide block mb-1.5">Assignee</label>
            <select
              value={assigneeId}
              onChange={(e) => setAssigneeId(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded bg-cream dark:bg-charcoal border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream"
            >
              <option value="">Select Researcher...</option>
              <option value="aarav">Aarav Sharma (Historical Specialization)</option>
              <option value="deepa">Deepa Patel (Cultural Advisor)</option>
            </select>
          </div>
          <div className="flex justify-end gap-2.5 pt-4">
            <Button variant="outline" size="sm" onClick={() => setActiveModal(null)}>Cancel</Button>
            <Button variant="primary" size="sm" disabled={!assigneeId} onClick={handleBulkAssign}>Confirm Assignment</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={activeModal === "approve"} onClose={() => setActiveModal(null)} title="Bulk Approve Contributions">
        <div className="space-y-4">
          <p className="text-xs text-alert font-bold">⚠️ Warning: You are about to bulk approve {selectedIds.length} contributions. This will ready them for publication.</p>
          <div>
            <label className="text-xs font-bold uppercase tracking-wide block mb-1.5">Internal Decision Note</label>
            <textarea
              rows={3}
              placeholder="Provide a verification reference or approval note..."
              value={modalText}
              onChange={(e) => setModalText(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20 dark:border-cream/20 text-charcoal dark:text-cream"
            />
          </div>
          <div className="flex justify-end gap-2.5 pt-4">
            <Button variant="outline" size="sm" onClick={() => setActiveModal(null)}>Cancel</Button>
            <Button variant="secondary" size="sm" onClick={handleBulkApprove}>Confirm Bulk Approve</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={activeModal === "reject"} onClose={() => setActiveModal(null)} title="Bulk Reject Contributions">
        <div className="space-y-4">
          <p className="text-xs text-alert font-bold">⚠️ Warning: You are about to reject {selectedIds.length} contributions.</p>
          <div>
            <label className="text-xs font-bold uppercase tracking-wide block mb-1.5">Reason for Rejection</label>
            <textarea
              rows={3}
              placeholder="Provide details for why these contributions are rejected..."
              value={modalText}
              onChange={(e) => setModalText(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded bg-cream/35 dark:bg-charcoal/35 border-charcoal/20"
            />
          </div>
          <div className="flex justify-end gap-2.5 pt-4">
            <Button variant="outline" size="sm" onClick={() => setActiveModal(null)}>Cancel</Button>
            <Button variant="danger" size="sm" onClick={handleBulkReject}>Confirm Bulk Reject</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={activeModal === "archive"} onClose={() => setActiveModal(null)} title="Bulk Archive Contributions">
        <div className="space-y-4">
          <p className="text-sm text-charcoal/70">Are you sure you want to archive the {selectedIds.length} selected contributions?</p>
          <div className="flex justify-end gap-2.5 pt-4">
            <Button variant="outline" size="sm" onClick={() => setActiveModal(null)}>Cancel</Button>
            <Button variant="danger" size="sm" onClick={handleBulkArchive}>Archive Contributions</Button>
          </div>
        </div>
      </Modal>
    </main>
  );
}
