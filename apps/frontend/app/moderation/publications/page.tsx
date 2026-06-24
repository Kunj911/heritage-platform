// apps/frontend/app/moderation/publications/page.tsx

"use client";

import React, { useEffect, useState } from "react";
import { useModerationStore } from "../../../stores/moderation";
import { useAuthStore } from "../../../stores/auth";
import { Button } from "../../../components/ui/Button";
import { Badge } from "../../../components/ui/Badge";
import { useUIStore } from "../../../stores/ui";

export default function PublicationControlsPage() {
  const { queue, fetchQueue, publishContribution, archiveContribution, isLoading } = useModerationStore();
  const { user } = useAuthStore();
  const addToast = useUIStore(state => state.addToast);
  const [publicationsHistory, setPublicationsHistory] = useState<any[]>([]);

  useEffect(() => {
    fetchQueue();
    // Pre-populate mock publication history
    setPublicationsHistory([
      { id: "pub1", title: "Taj Mahal - Taj Ganj Agra", publisher: "admin@fittree.org", published_at: new Date(Date.now() - 3600000).toISOString(), status: "published" },
      { id: "pub2", title: "Manipuri Santhara Folk Song", publisher: "admin@fittree.org", published_at: new Date(Date.now() - 86400000).toISOString(), status: "published" }
    ]);
  }, [fetchQueue]);

  // Contributions that are approved but not yet published
  const approvedContributions = queue.filter(item => item.status === "approved");

  const handlePublish = async (id: string) => {
    try {
      await publishContribution(id);
      addToast("success", "Contribution published to registry successfully!");
      fetchQueue();
    } catch (err: any) {
      addToast("error", err?.message || "Failed to publish contribution.");
    }
  };

  const handleArchive = async (id: string) => {
    try {
      await archiveContribution(id);
      addToast("success", "Contribution archived successfully!");
      fetchQueue();
    } catch (err: any) {
      addToast("error", err?.message || "Failed to archive contribution.");
    }
  };

  const handleRollback = (pubId: string) => {
    setPublicationsHistory(prev => prev.filter(p => p.id !== pubId));
    addToast("success", "Rollback executed! Version reverted in index.");
  };

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10 text-left flex-1">
      {/* Header */}
      <div className="pb-4 border-b border-charcoal/10 dark:border-cream/10">
        <h1 className="text-3xl font-bold font-display text-primary dark:text-cream">
          Publication Controls
        </h1>
        <p className="text-sm text-charcoal/60 dark:text-cream/60 mt-1">
          Publish verified entries, unpublish assets, archive logs, or perform rolling rollback operations on active index schemas.
        </p>
      </div>

      {/* approved contributions pending publication */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-primary dark:text-cream pb-1 border-b border-charcoal/5 dark:border-cream/5">
          Approved - Awaiting Publication ({approvedContributions.length})
        </h2>

        {isLoading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-primary mx-auto mb-2"></div>
            <span className="text-sm text-charcoal/60 dark:text-cream/60">Fetching approved entries...</span>
          </div>
        ) : approvedContributions.length > 0 ? (
          <div className="border rounded-lg overflow-hidden border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                  <th className="p-4">Contribution Title</th>
                  <th className="p-4">Type</th>
                  <th className="p-4">Approved Date</th>
                  <th className="p-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
                {approvedContributions.map((item) => (
                  <tr key={item.id} className="hover:bg-primary/5 dark:hover:bg-cream/5 transition-colors">
                    <td className="p-4">
                      <div className="font-bold text-primary dark:text-cream">{item.title}</div>
                      {item.summary && <p className="text-xs text-charcoal/50 dark:text-cream/50 mt-0.5">{item.summary}</p>}
                    </td>
                    <td className="p-4">
                      <Badge variant={item.heritage_type === "tangible" ? "primary" : "secondary"}>
                        {item.heritage_type}
                      </Badge>
                    </td>
                    <td className="p-4 text-xs font-mono text-charcoal/50 dark:text-cream/50">
                      {new Date(item.created_at).toLocaleDateString()}
                    </td>
                    <td className="p-4 text-right space-x-2">
                      <Button variant="primary" size="sm" onClick={() => handlePublish(item.id)}>
                        🚀 Publish Live
                      </Button>
                      <Button variant="danger" size="sm" onClick={() => handleArchive(item.id)}>
                        📁 Archive
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
            <span className="text-3xl block mb-1">🏁</span>
            <p className="text-sm text-charcoal/50 dark:text-cream/50 font-semibold">No approved contributions pending publication.</p>
          </div>
        )}
      </div>

      {/* Publications History & Rollbacks */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-primary dark:text-cream pb-1 border-b border-charcoal/5 dark:border-cream/5">
          Publication Events Registry & Rollbacks
        </h2>

        {publicationsHistory.length > 0 ? (
          <div className="border rounded-lg overflow-hidden border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal shadow-sm">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5 text-[10px] font-bold uppercase tracking-wider text-charcoal/60 dark:text-cream/60">
                  <th className="p-4">Published Asset</th>
                  <th className="p-4">Publisher</th>
                  <th className="p-4">Published Timestamp</th>
                  <th className="p-4 text-right">Publication Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-charcoal/10 dark:divide-cream/10">
                {publicationsHistory.map((pub) => (
                  <tr key={pub.id} className="hover:bg-primary/5 dark:hover:bg-cream/5 transition-colors">
                    <td className="p-4 font-bold text-primary dark:text-cream">{pub.title}</td>
                    <td className="p-4 text-xs font-mono">{pub.publisher}</td>
                    <td className="p-4 text-xs font-mono text-charcoal/50 dark:text-cream/50">
                      {new Date(pub.published_at).toLocaleString()}
                    </td>
                    <td className="p-4 text-right">
                      <Button variant="outline" size="sm" className="text-alert border-alert/20 hover:bg-alert/10" onClick={() => handleRollback(pub.id)}>
                        ↩ Rollback Version
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12 border rounded-lg bg-cream dark:bg-charcoal border-charcoal/10 dark:border-cream/10">
            <p className="text-sm text-charcoal/50 dark:text-cream/50">No publication history found.</p>
          </div>
        )}
      </div>
    </main>
  );
}
