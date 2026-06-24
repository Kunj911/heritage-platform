"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type { Family } from "../../../../types";

const EVENT_TYPES = [
  { value: "family_reunion", label: "Family Reunion", icon: "🤝" },
  { value: "wedding", label: "Wedding", icon: "💍" },
  { value: "birthday", label: "Birthday", icon: "🎂" },
  { value: "anniversary", label: "Anniversary", icon: "🎊" },
  { value: "religious", label: "Religious Event", icon: "🕯" },
  { value: "festival_gathering", label: "Festival Gathering", icon: "🎉" },
  { value: "community_event", label: "Community Event", icon: "👥" },
  { value: "business_celebration", label: "Business Celebration", icon: "🏢" },
  { value: "memorial_service", label: "Memorial Service", icon: "🕊" },
  { value: "custom", label: "Custom Event", icon: "📌" },
];

export default function NewEventPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({
    title: "", event_type: "family_reunion", description: "",
    event_date: "", event_year: undefined as number | undefined,
    start_date: "", end_date: "", location: "",
    visibility: "family_only", status: "planned",
    is_reunion: false, is_highlighted: false,
    cover_image: "", budget_total: undefined as number | undefined,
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeFamilyId || !form.title.trim()) return;
    setSaving(true);
    try {
      const payload: any = { ...form };
      if (form.event_year) payload.event_year = Number(form.event_year);
      if (form.budget_total) payload.budget_total = Number(form.budget_total);
      if (form.is_reunion) payload.event_type = "family_reunion";
      await familyService.addEventExtended(activeFamilyId, payload);
      router.push("/heritage/events-center");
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
        <Link href="/heritage/events-center" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Events Center</Link>
        <h1 className="text-3xl font-bold font-display text-text mb-8">Create New Event</h1>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="rounded-xl border border-border bg-bg-card p-6 space-y-5">
            <h2 className="font-bold font-display text-text">Basic Information</h2>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Event Title *</label>
              <input type="text" value={form.title} onChange={(e) => update("title", e.target.value)} required
                className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
            </div>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Event Type</label>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
                {EVENT_TYPES.map((t) => (
                  <button type="button" key={t.value} onClick={() => update("event_type", t.value)}
                    className={`flex items-center gap-1.5 px-3 py-2 rounded-lg border text-sm transition-colors ${
                      form.event_type === t.value ? "border-primary bg-primary/5 text-primary" : "border-border text-text-secondary hover:border-charcoal/30"
                    }`}
                  >
                    <span>{t.icon}</span><span>{t.label}</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Description</label>
              <textarea rows={3} value={form.description} onChange={(e) => update("description", e.target.value)}
                className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-text mb-1">Start Date</label>
                <input type="text" value={form.start_date} onChange={(e) => update("start_date", e.target.value)} placeholder="e.g. 2027-12-25"
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-1">End Date</label>
                <input type="text" value={form.end_date} onChange={(e) => update("end_date", e.target.value)} placeholder="e.g. 2027-12-26"
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-text mb-1">Year</label>
                <input type="number" value={form.event_year || ""} onChange={(e) => update("event_year", e.target.value ? parseInt(e.target.value) : undefined)}
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-1">Location</label>
                <input type="text" value={form.location} onChange={(e) => update("location", e.target.value)}
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-border bg-bg-card p-6 space-y-5">
            <h2 className="font-bold font-display text-text">Settings</h2>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-text mb-1">Visibility</label>
                <select value={form.visibility} onChange={(e) => update("visibility", e.target.value)}
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm">
                  <option value="family_only">Family Only</option>
                  <option value="public">Public</option>
                  <option value="private">Private</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-text mb-1">Status</label>
                <select value={form.status} onChange={(e) => update("status", e.target.value)}
                  className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm">
                  <option value="planned">Planned</option>
                  <option value="ongoing">Ongoing</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Cover Image URL</label>
              <input type="url" value={form.cover_image} onChange={(e) => update("cover_image", e.target.value)}
                className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
            </div>

            <div>
              <label className="block text-sm font-medium text-text mb-1">Budget Total (Rs.)</label>
              <input type="number" value={form.budget_total || ""} onChange={(e) => update("budget_total", e.target.value ? parseFloat(e.target.value) : undefined)}
                className="w-full px-4 py-2 rounded-lg border border-border bg-bg text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm" />
            </div>

            <div className="flex items-center gap-6">
              <label className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={form.is_reunion} onChange={(e) => update("is_reunion", e.target.checked)}
                  className="rounded border-border text-primary focus:ring-primary/30" />
                <span className="text-sm text-text">Mark as Reunion</span>
              </label>
              <label className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={form.is_highlighted} onChange={(e) => update("is_highlighted", e.target.checked)}
                  className="rounded border-border text-primary focus:ring-primary/30" />
                <span className="text-sm text-text">Highlight Event</span>
              </label>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button type="submit" disabled={saving || !form.title.trim()}
              className="px-6 py-2.5 bg-primary text-white rounded-lg hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm font-medium">
              {saving ? "Creating..." : "Create Event"}
            </button>
            <Link href="/heritage/events-center" className="px-4 py-2.5 text-sm text-text-secondary hover:text-text transition-colors">Cancel</Link>
          </div>
        </form>
      </div>
    </div>
  );
}
