"use client";

import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";
import type { PersonDTO } from "../../services/family-tree";

interface AddRelationshipModalProps {
  isOpen: boolean;
  onClose: () => void;
  persons: PersonDTO[];
  preselectedPersonId?: string;
  onSubmit: (parent_id: string, child_id: string, relationship_type: string) => Promise<void>;
}

export function AddRelationshipModal({
  isOpen,
  onClose,
  persons,
  preselectedPersonId,
  onSubmit,
}: AddRelationshipModalProps) {
  const [parentId, setParentId] = useState(preselectedPersonId || "");
  const [childId, setChildId] = useState("");
  const [relType, setRelType] = useState("biological");
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!parentId || !childId) return;
    setSaving(true);
    try {
      await onSubmit(parentId, childId, relType);
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Add Parent-Child Relationship">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Parent</label>
          <select
            value={parentId}
            onChange={(e) => setParentId(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">Select parent...</option>
            {persons.map((p) => (
              <option key={p.id} value={p.id}>
                {`${p.first_name} ${p.last_name || ""}`.trim()}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Child</label>
          <select
            value={childId}
            onChange={(e) => setChildId(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">Select child...</option>
            {persons.map((p) => (
              <option key={p.id} value={p.id}>
                {`${p.first_name} ${p.last_name || ""}`.trim()}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Relationship Type</label>
          <select
            value={relType}
            onChange={(e) => setRelType(e.target.value)}
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="biological">Biological</option>
            <option value="adoptive">Adoptive</option>
            <option value="step">Step</option>
            <option value="guardian">Guardian</option>
          </select>
        </div>

        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="outline" size="sm" onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" size="sm" isLoading={saving}>Add Relationship</Button>
        </div>
      </form>
    </Modal>
  );
}
