"use client";

import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import type { PersonDTO } from "../../services/family-tree";

interface AddMarriageModalProps {
  isOpen: boolean;
  onClose: () => void;
  persons: PersonDTO[];
  preselectedPersonId?: string;
  onSubmit: (spouse_1_id: string, spouse_2_id: string, marriage_date: string, status: string) => Promise<void>;
}

export function AddMarriageModal({
  isOpen,
  onClose,
  persons,
  preselectedPersonId,
  onSubmit,
}: AddMarriageModalProps) {
  const [spouse1Id, setSpouse1Id] = useState(preselectedPersonId || "");
  const [spouse2Id, setSpouse2Id] = useState("");
  const [marriageDate, setMarriageDate] = useState("");
  const [status, setStatus] = useState("active");
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!spouse1Id || !spouse2Id) return;
    if (spouse1Id === spouse2Id) return;
    setSaving(true);
    try {
      await onSubmit(spouse1Id, spouse2Id, marriageDate, status);
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Add Marriage">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Spouse 1</label>
          <select
            value={spouse1Id}
            onChange={(e) => setSpouse1Id(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">Select spouse...</option>
            {persons.map((p) => (
              <option key={p.id} value={p.id}>
                {`${p.first_name} ${p.last_name || ""}`.trim()}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Spouse 2</label>
          <select
            value={spouse2Id}
            onChange={(e) => setSpouse2Id(e.target.value)}
            required
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="">Select spouse...</option>
            {persons.map((p) => (
              <option key={p.id} value={p.id}>
                {`${p.first_name} ${p.last_name || ""}`.trim()}
              </option>
            ))}
          </select>
        </div>

        <Input
          label="Marriage Date"
          type="date"
          value={marriageDate}
          onChange={(e) => setMarriageDate(e.target.value)}
        />

        <div className="flex flex-col space-y-1.5">
          <label className="text-xs font-semibold tracking-wide text-text-secondary">Status</label>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20"
          >
            <option value="active">Active</option>
            <option value="divorced">Divorced</option>
            <option value="separated">Separated</option>
            <option value="widowed">Widowed</option>
          </select>
        </div>

        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="outline" size="sm" onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" size="sm" isLoading={saving}>Add Marriage</Button>
        </div>
      </form>
    </Modal>
  );
}
