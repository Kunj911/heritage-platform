"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyBranch, BranchHierarchyNode } from "../../../types";

const STATUS_STYLES: Record<string, string> = {
  active: "bg-green-100 text-green-700",
  inactive: "bg-gray-100 text-gray-500",
  dormant: "bg-yellow-100 text-yellow-700",
  merged: "bg-purple-100 text-purple-700",
};

export default function BranchesPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [branches, setBranches] = useState<FamilyBranch[]>([]);
  const [hierarchy, setHierarchy] = useState<BranchHierarchyNode[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<"list" | "hierarchy">("list");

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
    Promise.all([
      familyService.getBranches(activeFamilyId),
      familyService.getFullHierarchy(activeFamilyId),
    ])
      .then(([b, h]) => { setBranches(b); setHierarchy(h); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-48 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  const renderHierarchyNode = (node: BranchHierarchyNode, depth: number = 0) => (
    <div key={node.id} style={{ marginLeft: depth * 24 }} className="mb-2">
      <div className="flex items-center gap-2 p-3 rounded-lg border border-border bg-bg-card hover:shadow-sm transition-shadow">
        <div className="w-8 h-8 rounded-full bg-primary/10 text-primary flex items-center justify-center text-sm font-bold">
          {node.branch_name.charAt(0)}
        </div>
        <div className="flex-1">
          <Link href={`/heritage/branches/${node.id}`} className="font-medium text-text hover:text-primary">
            {node.branch_name}
          </Link>
          {node.location && <span className="text-xs text-text-muted ml-2">{node.location}</span>}
        </div>
        <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[node.status] || "bg-gray-100 text-gray-600"}`}>
          {node.status}
        </span>
        <span className="text-xs text-text-muted">{node.member_count} members</span>
      </div>
      {node.child_branches.map((child) => renderHierarchyNode(child, depth + 1))}
    </div>
  );

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
            <h1 className="text-3xl font-bold font-display text-text">Family Branches</h1>
            <p className="text-text-secondary mt-1">{branches.length} branches in {families[0]?.name || "your family"}</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex rounded-lg border border-border overflow-hidden">
              <button
                onClick={() => setViewMode("list")}
                className={`px-3 py-1.5 text-xs font-medium transition-colors ${viewMode === "list" ? "bg-primary text-white" : "text-text-secondary hover:text-text"}`}
              >List</button>
              <button
                onClick={() => setViewMode("hierarchy")}
                className={`px-3 py-1.5 text-xs font-medium transition-colors ${viewMode === "hierarchy" ? "bg-primary text-white" : "text-text-secondary hover:text-text"}`}
              >Hierarchy</button>
            </div>
            <Link
              href="/heritage/branches/insights"
              className="px-3 py-2 text-sm font-medium rounded-lg border border-border text-text-secondary hover:text-text hover:bg-bg-muted transition-colors"
            >Insights</Link>
            <Link
              href="/heritage/branches/new"
              className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium"
            >+ New Branch</Link>
          </div>
        </div>

        {viewMode === "hierarchy" && hierarchy.length > 0 && (
          <div className="mb-6 p-4 rounded-xl border border-border bg-bg-card">
            <h2 className="font-bold font-display text-text mb-4">Branch Hierarchy</h2>
            {hierarchy.map((node) => renderHierarchyNode(node))}
          </div>
        )}

        {viewMode === "list" && branches.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">🌿</div>
            <p className="text-text-muted text-sm">No branches yet. Create your first branch!</p>
          </div>
        ) : viewMode === "list" && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {branches.map((branch) => (
              <Link
                key={branch.id}
                href={`/heritage/branches/${branch.id}`}
                className="rounded-xl border border-border bg-bg-card hover:shadow-md transition-all overflow-hidden group"
              >
                <div className="p-5">
                  <div className="flex items-center gap-2 mb-3">
                    <div className="w-10 h-10 rounded-full bg-primary/10 text-primary flex items-center justify-center text-lg font-bold">
                      {branch.branch_name.charAt(0)}
                    </div>
                    <div className="flex-1">
                      <h3 className="text-lg font-bold font-display text-text group-hover:text-primary transition-colors">
                        {branch.branch_name}
                      </h3>
                      {branch.parent_branch_name && (
                        <span className="text-xs text-text-muted">Sub-branch of {branch.parent_branch_name}</span>
                      )}
                    </div>
                  </div>
                  <span className={`inline-block px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[branch.status] || "bg-gray-100 text-gray-600"}`}>
                    {branch.status}
                  </span>
                  <p className="text-sm text-text-secondary mt-2 line-clamp-2">{branch.description || branch.branch_story}</p>
                  <div className="flex items-center gap-3 mt-3 text-xs text-text-muted">
                    {branch.location && <span>📍 {branch.location}</span>}
                    {branch.founding_date && <span>📅 {branch.founding_date}</span>}
                    <span>{branch.member_count} members</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
