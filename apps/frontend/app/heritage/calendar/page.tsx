"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, CalendarEntry, CalendarData } from "../../../types";

const ENTRY_ICONS: Record<string, string> = {
  birthday: "🎂", anniversary: "🎊", family_event: "📅", festival: "🎉",
  reunion: "🤝", tradition: "🎭", custom: "📌", wedding: "💍",
  religious: "🕯", memorial: "🕊",
};

const MONTHS = ["January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December"];

export default function CalendarPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [calendar, setCalendar] = useState<CalendarData | null>(null);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filterType, setFilterType] = useState<string>("");
  const [filterYear, setFilterYear] = useState<number | undefined>(undefined);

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

  const loadCalendar = () => {
    if (!activeFamilyId) return;
    setLoading(true);
    const params: any = {};
    if (filterType) params.entry_type = filterType;
    if (filterYear) params.year = filterYear;
    familyService.getCalendar(activeFamilyId, params)
      .then(setCalendar)
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCalendar();
  }, [activeFamilyId, filterType, filterYear]);

  const handleGenerate = async () => {
    if (!activeFamilyId) return;
    try {
      await familyService.generateCalendarEntries(activeFamilyId);
      loadCalendar();
    } catch (err) {
      console.error(err);
    }
  };

  const groupedByMonth: Record<string, CalendarEntry[]> = {};
  if (calendar) {
    for (const entry of calendar.entries) {
      const month = entry.event_date ? MONTHS[new Date(entry.event_date).getMonth()] : "Other";
      if (!groupedByMonth[month]) groupedByMonth[month] = [];
      groupedByMonth[month].push(entry);
    }
  }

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

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center justify-between mb-8">
          <div>
            <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
            <h1 className="text-3xl font-bold font-display text-text">Family Calendar</h1>
            <p className="text-text-secondary mt-1">{calendar?.total || 0} events in the calendar</p>
          </div>
          <div className="flex gap-2">
            <button onClick={handleGenerate}
              className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium">
              Generate Birthdays & Anniversaries
            </button>
          </div>
        </div>

        <div className="flex items-center gap-3 mb-6">
          <select value={filterType} onChange={(e) => setFilterType(e.target.value)}
            className="px-3 py-2 rounded-lg border border-border bg-bg-card text-text text-sm focus:outline-none focus:ring-2 focus:ring-primary/30">
            <option value="">All Types</option>
            <option value="birthday">Birthdays</option>
            <option value="anniversary">Anniversaries</option>
            <option value="family_event">Family Events</option>
            <option value="festival">Festivals</option>
            <option value="reunion">Reunions</option>
            <option value="custom">Custom</option>
          </select>
          <input type="number" placeholder="Year" value={filterYear || ""} onChange={(e) => setFilterYear(e.target.value ? parseInt(e.target.value) : undefined)}
            className="w-24 px-3 py-2 rounded-lg border border-border bg-bg-card text-text text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
        </div>

        {!calendar || calendar.entries.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">📅</div>
            <p className="text-text-muted text-sm">No calendar entries yet. Generate birthdays & anniversaries from family members.</p>
          </div>
        ) : (
          <div className="space-y-8">
            {Object.entries(groupedByMonth).map(([month, entries]) => (
              <div key={month}>
                <h3 className="text-lg font-bold font-display text-text mb-3">{month}</h3>
                <div className="space-y-2">
                  {entries.map((entry) => (
                    <div key={entry.id} className="rounded-lg border border-border bg-bg-card p-3 flex items-center gap-3">
                      <span className="text-xl">{ENTRY_ICONS[entry.entry_type] || "📌"}</span>
                      <div className="flex-1">
                        <p className="text-sm font-medium text-text">{entry.title}</p>
                        <div className="flex items-center gap-2 text-xs text-text-muted mt-0.5">
                          <span className="capitalize">{entry.entry_type.replace(/_/g, " ")}</span>
                          {entry.event_year && <span>• {entry.event_year}</span>}
                          {entry.event_date && <span>• {entry.event_date}</span>}
                          {entry.auto_generated && <span className="px-1.5 py-0.5 rounded bg-blue-100 text-blue-700 text-[10px]">Auto</span>}
                          {entry.recurrence && <span className="text-text-muted">• {entry.recurrence}</span>}
                        </div>
                      </div>
                      {entry.event_id && (
                        <Link href={`/heritage/events/${entry.event_id}`} className="text-xs text-primary hover:underline">View</Link>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
