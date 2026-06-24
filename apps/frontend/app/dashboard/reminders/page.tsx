"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuthStore } from "../../../stores/auth";
import { useFamilyTreeStore } from "../../../stores/family-tree";
import { familyService } from "../../../services/family";
import type { Family } from "../../../types";

export default function RemindersPage() {
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const { persons, fetchTree, relationshipLabelMap, viewerId } = useFamilyTreeStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then((fams) => {
      setFamilies(fams);
      if (fams.length > 0) setActiveFamilyId(fams[0].id);
    }).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (activeFamilyId) fetchTree(activeFamilyId).catch(() => {});
  }, [activeFamilyId, fetchTree]);

  const reminders = persons
    .filter((p) => p.id !== viewerId)
    .flatMap((p) => {
      const items: { type: string; description: string; person_id: string; person_name: string; priority: string }[] = [];
      const name = `${p.first_name} ${p.last_name || ""}`.trim();
      const rel = relationshipLabelMap[p.id] || "Family Member";
      if (!p.photo_url) items.push({ type: "missing_photo", description: `Add a photo of ${name} (${rel})`, person_id: p.id, person_name: name, priority: "high" });
      if (!p.biography) items.push({ type: "missing_bio", description: `Write a biography for ${name} (${rel})`, person_id: p.id, person_name: name, priority: "medium" });
      if (p.living_status && p.generation_level! >= 3) items.push({ type: "missing_story", description: `Record a story from ${name} (${rel})`, person_id: p.id, person_name: name, priority: "high" });
      return items;
    });

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Dashboard</Link>
      <h1 className="text-2xl font-bold font-display text-text mb-1">Contribution Reminders</h1>
      <p className="text-sm text-text-secondary mb-6">{reminders.length} items needing your attention</p>

      <div className="space-y-3">
        {reminders.map((r, i) => (
          <div key={`${r.type}-${r.person_id}-${i}`} className="bg-bg-card border border-border rounded-xl p-4">
            <div className="flex items-start gap-3">
              <div className={`w-2 h-2 rounded-full mt-1.5 shrink-0 ${r.priority === "high" ? "bg-red-500" : "bg-amber-500"}`} />
              <div className="flex-1">
                <p className="text-sm font-bold text-text">{r.description}</p>
                <Link href={`/family/members`} className="text-[10px] text-primary hover:underline mt-1 inline-block">View member</Link>
              </div>
            </div>
          </div>
        ))}
        {reminders.length === 0 && (
          <div className="text-center py-12 text-text-muted text-sm">No reminders. You&apos;re all caught up!</div>
        )}
      </div>
    </div>
  );
}
