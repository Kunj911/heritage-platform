"use client";

import { useState } from "react";
import { Modal } from "../ui/Modal";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import type { PersonDTO } from "../../services/family-tree";

interface PersonFormData {
  first_name: string;
  middle_name: string;
  last_name: string;
  nickname: string;
  gender: "male" | "female" | "other";
  date_of_birth: string;
  date_of_death: string;
  living_status: boolean;
  birth_year: string;
  death_year: string;
  birth_place: string;
  death_place: string;
  native_village: string;
  photo_url: string;
  biography: string;
}

interface PersonFormProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: PersonFormData) => Promise<void>;
  initialData?: PersonDTO | null;
  title: string;
}

const emptyForm: PersonFormData = {
  first_name: "",
  middle_name: "",
  last_name: "",
  nickname: "",
  gender: "male",
  date_of_birth: "",
  date_of_death: "",
  living_status: true,
  birth_year: "",
  death_year: "",
  birth_place: "",
  death_place: "",
  native_village: "",
  photo_url: "",
  biography: "",
};

function personToForm(p: PersonDTO): PersonFormData {
  return {
    first_name: p.first_name,
    middle_name: p.middle_name || "",
    last_name: p.last_name || "",
    nickname: p.nickname || "",
    gender: p.gender,
    date_of_birth: p.date_of_birth || "",
    date_of_death: p.date_of_death || "",
    living_status: p.living_status,
    birth_year: p.birth_year?.toString() || "",
    death_year: p.death_year?.toString() || "",
    birth_place: p.birth_place || "",
    death_place: p.death_place || "",
    native_village: p.native_village || "",
    photo_url: p.photo_url || "",
    biography: p.biography || "",
  };
}

export function PersonForm({ isOpen, onClose, onSubmit, initialData, title }: PersonFormProps) {
  const [form, setForm] = useState<PersonFormData>(
    initialData ? personToForm(initialData) : emptyForm
  );
  const [saving, setSaving] = useState(false);

  const update = (field: keyof PersonFormData, value: string | boolean) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await onSubmit(form);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={title} className="max-w-xl">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-3 gap-3">
          <Input label="First Name *" value={form.first_name} onChange={(e) => update("first_name", e.target.value)} required />
          <Input label="Middle Name" value={form.middle_name} onChange={(e) => update("middle_name", e.target.value)} />
          <Input label="Last Name" value={form.last_name} onChange={(e) => update("last_name", e.target.value)} />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <Input label="Nickname" value={form.nickname} onChange={(e) => update("nickname", e.target.value)} />
          <div className="flex flex-col space-y-1.5">
            <label className="text-xs sm:text-sm font-semibold tracking-wide text-text-secondary">Gender *</label>
            <select
              value={form.gender}
              onChange={(e) => update("gender", e.target.value)}
              className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
            >
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
            </select>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="living_status"
            checked={form.living_status}
            onChange={(e) => update("living_status", e.target.checked)}
            className="rounded border-border"
          />
          <label htmlFor="living_status" className="text-sm text-text">Living</label>
        </div>

        <div className="grid grid-cols-2 gap-3">
          {form.living_status ? (
            <Input label="Birth Year" type="number" value={form.birth_year} onChange={(e) => update("birth_year", e.target.value)} />
          ) : (
            <>
              <Input label="Birth Year" type="number" value={form.birth_year} onChange={(e) => update("birth_year", e.target.value)} />
              <Input label="Death Year" type="number" value={form.death_year} onChange={(e) => update("death_year", e.target.value)} />
            </>
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <Input label="Date of Birth" type="date" value={form.date_of_birth} onChange={(e) => update("date_of_birth", e.target.value)} />
          {!form.living_status && (
            <Input label="Date of Death" type="date" value={form.date_of_death} onChange={(e) => update("date_of_death", e.target.value)} />
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <Input label="Birth Place" value={form.birth_place} onChange={(e) => update("birth_place", e.target.value)} />
          <Input label="Death Place" value={form.death_place} onChange={(e) => update("death_place", e.target.value)} />
        </div>

        <Input label="Native Village" value={form.native_village} onChange={(e) => update("native_village", e.target.value)} />

        <Input label="Photo URL" value={form.photo_url} onChange={(e) => update("photo_url", e.target.value)} />

        <div className="flex flex-col space-y-1.5">
          <label className="text-xs sm:text-sm font-semibold tracking-wide text-text-secondary">Biography</label>
          <textarea
            value={form.biography}
            onChange={(e) => update("biography", e.target.value)}
            rows={3}
            className="w-full px-3.5 py-2.5 text-sm border rounded-md bg-surface border-border text-text placeholder-text-muted focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary resize-none"
          />
        </div>

        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="outline" size="sm" onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" size="sm" isLoading={saving}>
            {initialData ? "Save Changes" : "Add Person"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
