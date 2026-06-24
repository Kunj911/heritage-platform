"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { Family, FamilyRole, FamilyMember, FamilyBranch } from "../../../../types";

const ROLE_HIERARCHY = [
  { level: 1, role: "Family Member", value: "family_member", description: "View/create content" },
  { level: 2, role: "Branch Admin", value: "branch_admin", description: "Manage branch content" },
  { level: 3, role: "Family Historian", value: "family_historian", description: "Validate/verify content" },
  { level: 4, role: "Archivist", value: "archivist", description: "Manage documents/media" },
  { level: 5, role: "Family Administrator", value: "family_administrator", description: "Full control" },
];

const ROLE_BADGES: Record<string, string> = {
  family_member: "bg-blue-500/20 text-blue-300",
  branch_admin: "bg-green-500/20 text-green-300",
  family_historian: "bg-purple-500/20 text-purple-300",
  archivist: "bg-orange-500/20 text-orange-300",
  family_administrator: "bg-red-500/20 text-red-300",
};

const ROLE_LABELS: Record<string, string> = {
  family_member: "Family Member",
  branch_admin: "Branch Admin",
  family_historian: "Family Historian",
  archivist: "Archivist",
  family_administrator: "Family Administrator",
};

export default function FamilyRolesPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [roles, setRoles] = useState<FamilyRole[]>([]);
  const [members, setMembers] = useState<FamilyMember[]>([]);
  const [branches, setBranches] = useState<FamilyBranch[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editRole, setEditRole] = useState<string>("");
  const [editBranchId, setEditBranchId] = useState<string>("");
  const [removingId, setRemovingId] = useState<string | null>(null);
  const [assigning, setAssigning] = useState(false);

  const [form, setForm] = useState({
    family_member_id: "",
    role: "family_member",
    branch_id: "",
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
    setLoading(true);
    Promise.all([
      familyService.getFamilyRoles(activeFamilyId),
      familyService.getMembers(activeFamilyId),
      familyService.getBranches(activeFamilyId),
    ])
      .then(([r, m, b]) => { setRoles(r); setMembers(m); setBranches(b); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const handleAssign = async () => {
    if (!activeFamilyId || !form.family_member_id) return;
    setAssigning(true);
    try {
      const payload: Partial<FamilyRole> = {
        family_member_id: form.family_member_id,
        role: form.role,
      };
      if (form.branch_id) payload.branch_id = form.branch_id;
      const newRole = await familyService.assignFamilyRole(activeFamilyId, payload);
      setRoles([newRole, ...roles]);
      setForm({ family_member_id: "", role: "family_member", branch_id: "" });
    } catch (e) { console.error(e); }
    finally { setAssigning(false); }
  };

  const handleEdit = async (roleId: string) => {
    if (!activeFamilyId) return;
    try {
      const payload: Partial<FamilyRole> = { role: editRole };
      if (editBranchId) payload.branch_id = editBranchId;
      const updated = await familyService.updateFamilyRole(activeFamilyId, roleId, payload);
      setRoles(roles.map((r) => (r.id === roleId ? { ...r, ...updated } : r)));
      setEditingId(null);
    } catch (e) { console.error(e); }
  };

  const handleRemove = async (roleId: string) => {
    if (!activeFamilyId) return;
    try {
      await familyService.removeFamilyRole(activeFamilyId, roleId);
      setRoles(roles.filter((r) => r.id !== roleId));
      setRemovingId(null);
    } catch (e) { console.error(e); }
  };

  const startEdit = (role: FamilyRole) => {
    setEditingId(role.id);
    setEditRole(role.role);
    setEditBranchId(role.branch_id || "");
  };

  const formatDate = (dateStr: string) => {
    try {
      return new Date(dateStr).toLocaleDateString("en-US", {
        year: "numeric", month: "short", day: "numeric",
      });
    } catch { return dateStr; }
  };

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-64 bg-charcoal/10 rounded" />
            <div className="h-40 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Dashboard</Link>

        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold font-display text-text">Family Role System</h1>
            <p className="text-text-secondary mt-1">Manage family permissions and responsibilities</p>
          </div>
        </div>

        {/* Role Hierarchy Summary */}
        <div className="rounded-xl border border-border bg-bg-card p-6 mb-8">
          <h2 className="text-xl font-bold font-display text-text mb-4">Role Hierarchy</h2>
          <div className="space-y-3">
            {ROLE_HIERARCHY.map((r) => (
              <div key={r.value} className="flex items-center gap-4 p-3 rounded-lg bg-bg-muted">
                <span className={`text-xs font-bold w-6 h-6 rounded-full flex items-center justify-center shrink-0 ${ROLE_BADGES[r.value]}`}>{r.level}</span>
                <div className="flex-1">
                  <span className="text-sm font-medium text-text">{r.role}</span>
                  <span className="text-xs text-text-muted ml-2">({r.description})</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Assign Role Form */}
        <div className="rounded-xl border border-border bg-bg-card p-6 mb-8">
          <h2 className="text-xl font-bold font-display text-text mb-4">Assign New Role</h2>
          <div className="flex flex-wrap gap-3 items-end">
            <div className="flex-1 min-w-[200px]">
              <label className="block text-xs text-text-muted mb-1">Member</label>
              <select
                value={form.family_member_id}
                onChange={(e) => setForm({ ...form, family_member_id: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm"
              >
                <option value="">Select member...</option>
                {members.map((m) => (
                  <option key={m.id} value={m.id}>{m.first_name} {m.last_name || ""}</option>
                ))}
              </select>
            </div>
            <div className="min-w-[160px]">
              <label className="block text-xs text-text-muted mb-1">Role</label>
              <select
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm"
              >
                {ROLE_HIERARCHY.map((r) => (
                  <option key={r.value} value={r.value}>{r.role}</option>
                ))}
              </select>
            </div>
            <div className="min-w-[160px]">
              <label className="block text-xs text-text-muted mb-1">Branch (optional)</label>
              <select
                value={form.branch_id}
                onChange={(e) => setForm({ ...form, branch_id: e.target.value })}
                className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm"
              >
                <option value="">All Branches</option>
                {branches.map((b) => (
                  <option key={b.id} value={b.id}>{b.branch_name}</option>
                ))}
              </select>
            </div>
            <button
              onClick={handleAssign}
              disabled={assigning || !form.family_member_id}
              className="px-4 py-2 bg-primary text-white rounded-lg text-sm disabled:opacity-50"
            >
              {assigning ? "Assigning..." : "Assign Role"}
            </button>
          </div>
        </div>

        {/* Current Roles Table */}
        <div className="rounded-xl border border-border bg-bg-card overflow-hidden">
          <div className="p-4 border-b border-border">
            <h2 className="text-xl font-bold font-display text-text">Current Roles</h2>
          </div>
          {roles.length === 0 ? (
            <div className="p-8 text-center text-text-muted text-sm">No roles assigned yet.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-text-muted text-xs uppercase tracking-wider">
                    <th className="text-left px-4 py-3 font-medium">Member Name</th>
                    <th className="text-left px-4 py-3 font-medium">Role</th>
                    <th className="text-left px-4 py-3 font-medium">Branch</th>
                    <th className="text-left px-4 py-3 font-medium">Assigned At</th>
                    <th className="text-right px-4 py-3 font-medium">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {roles.map((role) => (
                    <tr key={role.id} className="border-b border-border last:border-0">
                      <td className="px-4 py-3 text-text">{role.member_name || role.family_member_id}</td>
                      <td className="px-4 py-3">
                        {editingId === role.id ? (
                          <select
                            value={editRole}
                            onChange={(e) => setEditRole(e.target.value)}
                            className="px-2 py-1 rounded border border-border bg-bg text-text text-xs"
                          >
                            {ROLE_HIERARCHY.map((r) => (
                              <option key={r.value} value={r.value}>{r.role}</option>
                            ))}
                          </select>
                        ) : (
                          <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${ROLE_BADGES[role.role] || "bg-gray-500/20 text-gray-300"}`}>
                            {ROLE_LABELS[role.role] || role.role}
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-text-secondary">
                        {editingId === role.id ? (
                          <select
                            value={editBranchId}
                            onChange={(e) => setEditBranchId(e.target.value)}
                            className="px-2 py-1 rounded border border-border bg-bg text-text text-xs"
                          >
                            <option value="">All Branches</option>
                            {branches.map((b) => (
                              <option key={b.id} value={b.id}>{b.branch_name}</option>
                            ))}
                          </select>
                        ) : (
                          role.branch_name || (role.branch_id ? "Branch" : "—")
                        )}
                      </td>
                      <td className="px-4 py-3 text-text-secondary">{formatDate(role.assigned_at)}</td>
                      <td className="px-4 py-3 text-right">
                        {editingId === role.id ? (
                          <div className="flex items-center justify-end gap-2">
                            <button onClick={() => handleEdit(role.id)} className="text-xs text-green-400 hover:text-green-300">Save</button>
                            <button onClick={() => setEditingId(null)} className="text-xs text-text-muted hover:text-text">Cancel</button>
                          </div>
                        ) : removingId === role.id ? (
                          <div className="flex items-center justify-end gap-2">
                            <span className="text-xs text-text-muted">Remove?</span>
                            <button onClick={() => handleRemove(role.id)} className="text-xs text-red-400 hover:text-red-300">Yes</button>
                            <button onClick={() => setRemovingId(null)} className="text-xs text-text-muted hover:text-text">No</button>
                          </div>
                        ) : (
                          <div className="flex items-center justify-end gap-2">
                            <button onClick={() => startEdit(role)} className="text-xs text-text-muted hover:text-text">Edit</button>
                            <button onClick={() => setRemovingId(role.id)} className="text-xs text-red-400 hover:text-red-300">Remove</button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
