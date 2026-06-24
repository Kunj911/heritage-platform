"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { Family, FamilyBranch } from "../../../../types";

export default function NewBranchPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [allBranches, setAllBranches] = useState<FamilyBranch[]>([]);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({
    branch_name: "", description: "", founder_id: "",
    founding_date: "", location: "", parent_branch_id: "",
    status: "active", branch_story: "",
  });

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
    familyService.getBranches(activeFamilyId).then(setAllBranches).catch(() => {});
  }, [activeFamilyId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeFamilyId || !form.branch_name.trim()) return;
    setSaving(true);
    try {
      const payload: any = { ...form };
      if (!payload.parent_branch_id) delete payload.parent_branch_id;
      if (!payload.founder_id) delete payload.founder_id;
      await familyService.createBranch(activeFamilyId, payload);
      router.push("/heritage/branches");
    } catch (err) {
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  const update = (field: string, value: any) => setForm((prev) => ({ ...prev, [field]: value }));

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/heritage/branches" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Branches</Link>
        <h1 className="text-3xl font-bold font-display text-text mb-8">Create New Branch</h1>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="rounded-xl border border-border bg-bg-card p-6 space-y-5">
            <h2 className="font-bold font-display text-text">Branch Information</h2>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Branch Name *</label>
              <input value={form.branch_name} onChange={(e) => update("branch_name", e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Description</label>
              <textarea value={form.description} onChange={(e) => update("description", e.target.value)} rows={3}
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-text mb-1">Founding Date</label>
                <input value={form.founding_date} onChange={(e) => update("founding_date", e.target.value)} placeholder="e.g. 1958"
                  className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30" />
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-1">Location</label>
                <input value={form.location} onChange={(e) => update("location", e.target.value)} placeholder="e.g. Ahmedabad, India"
                  className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30" />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-text mb-1">Parent Branch</label>
                <select value={form.parent_branch_id} onChange={(e) => update("parent_branch_id", e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30">
                  <option value="">None (Root Branch)</option>
                  {allBranches.map((b) => (
                    <option key={b.id} value={b.id}>{b.branch_name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-1">Status</label>
                <select value={form.status} onChange={(e) => update("status", e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30">
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                  <option value="dormant">Dormant</option>
                  <option value="merged">Merged</option>
                </select>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-border bg-bg-card p-6 space-y-5">
            <h2 className="font-bold font-display text-text">Branch Story</h2>
            <div>
              <label className="block text-sm font-medium text-text mb-1">Story</label>
              <textarea value={form.branch_story} onChange={(e) => update("branch_story", e.target.value)} rows={5}
                placeholder="Tell the story of this branch - how it was formed, its journey, and its significance..."
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
          </div>

          <div className="flex gap-3">
            <button type="submit" disabled={saving || !form.branch_name.trim()}
              className="px-6 py-2.5 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium disabled:opacity-50">
              {saving ? "Creating..." : "Create Branch"}
            </button>
            <Link href="/heritage/branches"
              className="px-6 py-2.5 rounded-lg border border-border text-text-secondary hover:text-text transition-colors text-sm font-medium">
              Cancel
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}
