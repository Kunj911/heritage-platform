"use client";

import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ReactFlowProvider } from "@xyflow/react";
import { useAuthStore } from "../../../stores/auth";
import { useFamilyTreeStore } from "../../../stores/family-tree";
import { familyService } from "../../../services/family";
import type { Family } from "../../../types";
import FamilyTreeView from "./components/FamilyTree";
import FamilyExplorer from "./components/FamilyExplorer";
import MobileFamilyTree from "../../../components/mobile/MobileFamilyTree";
import { COLORS } from "./utils/constants";

export default function FamilyTreePage() {
  return (
    <ReactFlowProvider>
      <FamilyTreeInner />
    </ReactFlowProvider>
  );
}

function FamilyTreeInner() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const {
    persons,
    relationships,
    marriages,
    isLoading,
    error,
    fetchTree,
    setSelectedPersonId,
    selectedPersonId,
    showExplorer,
    viewerId,
  } = useFamilyTreeStore();

  const { user } = useAuthStore();
  const { setViewerId } = useFamilyTreeStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [loadingFamily, setLoadingFamily] = useState(true);
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 768);
    check();
    window.addEventListener("resize", check);
    return () => window.removeEventListener("resize", check);
  }, []);

  // Redirect if not authenticated
  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  // Set viewerId from auth user's linked person
  useEffect(() => {
    if (user?.linked_person_id) {
      setViewerId(user.linked_person_id);
    }
  }, [user?.linked_person_id, setViewerId]);

  // Load families
  useEffect(() => {
    if (!isAuthenticated) return;
    setLoadingFamily(true);
    familyService
      .getFamilies()
      .then((fams) => {
        setFamilies(fams);
        if (fams.length > 0) {
          setActiveFamilyId(fams[0].id);
        }
      })
      .catch(() => {})
      .finally(() => setLoadingFamily(false));
  }, [isAuthenticated]);

  // Fetch tree
  useEffect(() => {
    if (activeFamilyId) {
      fetchTree(activeFamilyId).catch(() => {});
    }
  }, [activeFamilyId, fetchTree]);

  const activeFamily = families.find((f) => f.id === activeFamilyId);

  const handleSelectPerson = useCallback(
    (id: string) => {
      setSelectedPersonId(id);
    },
    [setSelectedPersonId],
  );

  const handleClosePanel = useCallback(() => {
    setSelectedPersonId(null);
  }, [setSelectedPersonId]);

  if (authLoading) return null;
  if (!isAuthenticated) return null;

  if (loadingFamily) {
    return (
      <div className="flex-1 flex items-center justify-center" style={{ backgroundColor: COLORS.BG_CANVAS }}>
        <div className="text-slate-300 text-sm">Loading family data...</div>
      </div>
    );
  }

  if (families.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center" style={{ backgroundColor: COLORS.BG_CANVAS }}>
        <div className="text-center max-w-md p-8">
          <p className="text-lg font-semibold text-red-400 mb-2">No Family Found</p>
          <p className="text-sm text-slate-400">
            You don&apos;t have any family data yet. Please run the seed script to set up demo data.
          </p>
          <Link
            href="/"
            className="mt-4 inline-block text-sm text-amber-400 hover:text-amber-300 underline"
          >
            &larr; Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  // Mobile: use compact tree view
  if (isMobile) {
    return <MobileFamilyTree />;
  }

  // Desktop: use the full React Flow tree
  return (
    <div className="flex-1 w-full h-screen flex flex-col relative" style={{ backgroundColor: COLORS.BG_CANVAS }}>
      {/* Toolbar */}
      <div
        className="flex items-center justify-between px-4 py-2 shrink-0 flex-wrap gap-2"
        style={{ backgroundColor: COLORS.BG_PANEL, borderBottom: `1px solid ${COLORS.CARD_BORDER}` }}
      >
        <div className="flex items-center gap-3">
          <Link href="/" className="text-sm text-slate-400 hover:text-white transition-colors">
            &larr; Dashboard
          </Link>
          <h1 className="text-lg font-bold font-display text-white">
            {activeFamily?.name || "Family"} Tree
          </h1>
          <span className="text-[10px] text-slate-500">({persons.length} members)</span>
        </div>
      </div>

      {/* Main content */}
      <div className="flex flex-1 overflow-hidden">
        {/* Loading overlay */}
        {(isLoading || error) && (
          <div className="absolute inset-0 z-10 flex items-center justify-center" style={{ backgroundColor: "rgba(15,23,42,0.85)" }}>
            {isLoading && <div className="text-slate-300 text-sm">Loading family tree data...</div>}
            {error && !isLoading && (
              <div className="text-red-400 text-center max-w-md p-4">
                <p className="text-lg font-semibold mb-2">Could not load family tree</p>
                <p className="text-sm text-slate-400 mb-4">{error}</p>
                <button
                  onClick={() => activeFamilyId && fetchTree(activeFamilyId)}
                  className="text-xs px-3 py-1.5 rounded bg-slate-700 text-slate-300 hover:bg-slate-600 border border-slate-600"
                >
                  Retry
                </button>
              </div>
            )}
          </div>
        )}

        {/* Tree canvas */}
        <FamilyTreeView
          persons={persons}
          relationships={relationships}
          marriages={marriages}
          onSelectPerson={handleSelectPerson}
        />

        {/* Side panel */}
        {showExplorer && activeFamilyId && (
          <FamilyExplorer
            persons={persons}
            relationships={relationships}
            marriages={marriages}
            familyId={activeFamilyId}
            onSelectPerson={handleSelectPerson}
            onClose={handleClosePanel}
          />
        )}
      </div>
    </div>
  );
}
