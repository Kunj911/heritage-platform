"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, ArchiveDocument } from "../../../types";

const DOC_TYPES = ["all", "letter", "certificate", "photo", "map", "newspaper", "legal", "journal", "other"];

export default function ArchivePage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [documents, setDocuments] = useState<ArchiveDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then((fams) => {
      setFamilies(fams);
      if (fams.length > 0) setActiveFamilyId(fams[0].id);
    }).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!activeFamilyId) return;
    setLoading(true);
    const docType = filter === "all" ? undefined : filter;
    familyService.getArchiveDocuments(activeFamilyId, docType)
      .then(setDocuments)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, filter]);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <h1 className="text-3xl font-bold font-display text-text">Document Archive</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Preserved documents of the ${families[0].name}` : "Archive vault"}
          </p>
        </div>

        <div className="flex gap-2 mb-8 flex-wrap">
          {DOC_TYPES.map((t) => (
            <button
              key={t}
              onClick={() => setFilter(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                filter === t
                  ? "bg-primary text-white"
                  : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {documents.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No documents found.</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {documents.map((doc) => (
              <div key={doc.id} className="rounded-xl bg-bg-card border border-border p-6 hover:shadow-md transition-all">
                <div className="flex items-center gap-3 mb-3">
                  <div className="w-10 h-10 rounded-lg bg-primary/10 text-primary flex items-center justify-center text-lg">
                    {doc.document_type === "photo" ? "🖼" : doc.document_type === "letter" ? "✉" : doc.document_type === "certificate" ? "📜" : doc.document_type === "map" ? "🗺" : doc.document_type === "newspaper" ? "📰" : doc.document_type === "legal" ? "⚖" : doc.document_type === "journal" ? "📓" : "📄"}
                  </div>
                  <div>
                    <span className="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                      {doc.document_type}
                    </span>
                  </div>
                </div>
                <h3 className="text-lg font-bold font-display text-text mb-2">{doc.title}</h3>
                {doc.description && (
                  <p className="text-sm text-text-secondary leading-relaxed mb-4 line-clamp-3">{doc.description}</p>
                )}
                {doc.tags && doc.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-3">
                    {doc.tags.map((tag, i) => (
                      <span key={i} className="px-2 py-0.5 rounded-full bg-bg-muted text-text-muted text-xs">{tag}</span>
                    ))}
                  </div>
                )}
                <div className="flex items-center gap-3 text-xs text-text-muted pt-3 border-t border-border">
                  {doc.uploaded_by && <span>Uploaded by {doc.uploaded_by}</span>}
                  <span className={`px-1.5 py-0.5 rounded-full text-xs ${
                    doc.visibility === "public" ? "bg-green-500/10 text-green-600" :
                    doc.visibility === "family_only" ? "bg-blue-500/10 text-blue-600" :
                    "bg-yellow-500/10 text-yellow-600"
                  }`}>
                    {doc.visibility?.replace("_", " ")}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
