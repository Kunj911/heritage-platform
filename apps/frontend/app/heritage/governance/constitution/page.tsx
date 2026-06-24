"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { FamilyConstitution } from "../../../../types";

const SECTIONS: { key: keyof FamilyConstitution; label: string; icon: string }[] = [
  { key: "family_values", label: "Family Values", icon: "💎" },
  { key: "family_mission", label: "Family Mission", icon: "🎯" },
  { key: "family_vision", label: "Family Vision", icon: "🔭" },
  { key: "guiding_principles", label: "Guiding Principles", icon: "⚖️" },
  { key: "important_traditions", label: "Important Traditions", icon: "🎭" },
  { key: "community_expectations", label: "Community Expectations", icon: "🤝" },
];

export default function ConstitutionPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [constitution, setConstitution] = useState<FamilyConstitution | null>(null);
  const [editData, setEditData] = useState<Partial<FamilyConstitution>>({});
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [families, setFamilies] = useState<any[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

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
    familyService.getConstitution(activeFamilyId)
      .then((c) => {
        setConstitution(c);
        setEditData({
          family_values: c.family_values || "",
          family_mission: c.family_mission || "",
          family_vision: c.family_vision || "",
          guiding_principles: c.guiding_principles || "",
          important_traditions: c.important_traditions || "",
          community_expectations: c.community_expectations || "",
        });
      })
      .catch(() => setConstitution(null))
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const handleCreate = async () => {
    if (!activeFamilyId) return;
    setSaving(true);
    try {
      const payload: Partial<FamilyConstitution> = {
        family_values: "",
        family_mission: "",
        family_vision: "",
        guiding_principles: "",
        important_traditions: "",
        community_expectations: "",
      };
      const c = await familyService.createConstitution(activeFamilyId, payload);
      setConstitution(c);
      setEditData({
        family_values: "",
        family_mission: "",
        family_vision: "",
        guiding_principles: "",
        important_traditions: "",
        community_expectations: "",
      });
      setEditing(true);
    } catch (e) {
      console.error(e);
    } finally {
      setSaving(false);
    }
  };

  const handleSave = async () => {
    if (!activeFamilyId) return;
    setSaving(true);
    try {
      if (constitution) {
        const c = await familyService.updateConstitution(activeFamilyId, editData);
        setConstitution(c);
      } else {
        const c = await familyService.createConstitution(activeFamilyId, editData);
        setConstitution(c);
      }
      setEditing(false);
    } catch (e) {
      console.error(e);
    } finally {
      setSaving(false);
    }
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
        <Link href="/heritage" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Heritage</Link>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold font-display text-text">Family Constitution</h1>
            <p className="text-text-secondary mt-1">Governance Document for Generations</p>
          </div>
          <div className="flex gap-3">
            {constitution && (
              <button
                onClick={() => setEditing(!editing)}
                className="px-4 py-2 rounded-lg text-sm border border-border bg-bg-card text-text hover:bg-bg-muted transition-colors"
              >
                {editing ? "Cancel" : "Edit"}
              </button>
            )}
            {!constitution && (
              <button
                onClick={handleCreate}
                disabled={saving}
                className="px-4 py-2 rounded-lg text-sm bg-primary text-white hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                {saving ? "Creating..." : "Create Constitution"}
              </button>
            )}
            {editing && (
              <button
                onClick={handleSave}
                disabled={saving}
                className="px-4 py-2 rounded-lg text-sm bg-primary text-white hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save"}
              </button>
            )}
          </div>
        </div>

        {!constitution && !editing ? (
          <div className="rounded-xl border border-border bg-bg-card p-12 text-center">
            <p className="text-text-muted mb-4">No constitution has been created for this family yet.</p>
            <button
              onClick={handleCreate}
              disabled={saving}
              className="px-6 py-3 rounded-lg bg-primary text-white hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {saving ? "Creating..." : "Create Constitution"}
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {SECTIONS.map(({ key, label, icon }) => (
                <div
                  key={key}
                  className="rounded-xl border border-border bg-bg-card p-4 hover:shadow-sm transition-shadow"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <span className="text-2xl">{icon}</span>
                    <h3 className="font-bold font-display text-text">{label}</h3>
                  </div>
                  {editing ? (
                    <textarea
                      value={(editData[key] as string) || ""}
                      onChange={(e) => setEditData({ ...editData, [key]: e.target.value })}
                      placeholder={`Define the ${label.toLowerCase()}...`}
                      rows={5}
                      className="w-full px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm resize-y focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                  ) : (
                    <div className="text-sm text-text leading-relaxed whitespace-pre-wrap min-h-[5rem]">
                      {constitution?.[key] ? (
                        constitution[key]
                      ) : (
                        <span className="text-text-muted italic">Not yet defined</span>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {constitution?.updated_at && (
              <p className="text-xs text-text-muted text-right">
                Last updated: {new Date(constitution.updated_at).toLocaleDateString("en-US", {
                  year: "numeric", month: "long", day: "numeric"
                })}
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
