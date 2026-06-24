"use client";

import { useState, useEffect } from "react";
import { useFamilyTreeStore } from "../../stores/family-tree";
import Link from "next/link";

interface Reminder {
  id: string;
  type: "missing_photo" | "missing_bio" | "missing_story" | "missing_migration" | "missing_recipe";
  person_id: string;
  person_name: string;
  relationship: string;
  description: string;
  priority: "high" | "medium" | "low";
}

export function ContributionReminders() {
  const { persons, relationshipLabelMap, viewerId } = useFamilyTreeStore();
  const [reminders, setReminders] = useState<Reminder[]>([]);

  useEffect(() => {
    if (!persons.length) return;
    const generated: Reminder[] = [];
    persons.forEach((p) => {
      if (p.id === viewerId) return;
      const rel = p.id === viewerId ? "You" : (relationshipLabelMap[p.id] || "Family Member");
      if (!p.photo_url) {
        generated.push({
          id: `photo-${p.id}`,
          type: "missing_photo",
          person_id: p.id,
          person_name: `${p.first_name} ${p.last_name || ""}`.trim(),
          relationship: rel,
          description: `Add a photo of ${p.first_name}`,
          priority: "high",
        });
      }
      if (!p.biography) {
        generated.push({
          id: `bio-${p.id}`,
          type: "missing_bio",
          person_id: p.id,
          person_name: `${p.first_name} ${p.last_name || ""}`.trim(),
          relationship: rel,
          description: `Write a biography for ${p.first_name}`,
          priority: "medium",
        });
      }
    });
    setReminders(generated.slice(0, 10));
  }, [persons, relationshipLabelMap, viewerId]);

  if (!reminders.length) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-xs font-bold text-text uppercase tracking-wider">Contribution Reminders</h3>
        <span className="text-[10px] text-text-muted">{reminders.length} items</span>
      </div>
      {reminders.slice(0, 5).map((r) => (
        <div key={r.id} className="bg-bg-card border border-border rounded-xl p-3">
          <div className="flex items-start gap-3">
            <div className={`w-2 h-2 rounded-full mt-1.5 shrink-0 ${
              r.priority === "high" ? "bg-red-500" : "bg-amber-500"
            }`} />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-bold text-text">{r.description}</p>
              <p className="text-[10px] text-text-muted">{r.relationship}</p>
            </div>
          </div>
        </div>
      ))}
      {reminders.length > 5 && (
        <Link href="/dashboard/reminders" className="block text-center text-[10px] text-primary hover:underline">
          View all {reminders.length} reminders
        </Link>
      )}
    </div>
  );
}
