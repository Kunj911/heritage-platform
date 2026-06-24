"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyEvent } from "../../../types";

const EVENT_TYPES = ["all", "birth", "marriage", "migration", "achievement", "milestone", "other"];

export default function EventsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [events, setEvents] = useState<FamilyEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");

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
    familyService.getEvents(activeFamilyId)
      .then(setEvents)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const filtered = filter === "all" ? events : events.filter((e) => e.event_type === filter);

  const eventTypeIcons: Record<string, string> = {
    birth: "✨", marriage: "💍", migration: "🧭", achievement: "🏆", milestone: "⭐", other: "📅",
  };

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-32 bg-charcoal/10 rounded" />
            <div className="h-20 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-10">
          <Link href="/" className="text-sm text-text-secondary hover:text-text mb-2 inline-block">&larr; Back to Dashboard</Link>
          <h1 className="text-3xl font-bold font-display text-text">Family Timeline</h1>
          <p className="text-text-secondary mt-1">
            {families[0]?.name ? `Key events in the ${families[0].name} story` : "Family events"}
          </p>
        </div>

        <div className="flex gap-2 mb-8 flex-wrap">
          {EVENT_TYPES.map((t) => (
            <button
              key={t}
              onClick={() => setFilter(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                filter === t
                  ? "bg-primary text-white"
                  : "bg-bg-card border border-border text-text-secondary hover:text-text"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12 text-text-muted text-sm">No events found.</div>
        ) : (
          <div className="relative">
            <div className="absolute left-8 top-0 bottom-0 w-px bg-border hidden sm:block" />
            <div className="space-y-8">
              {filtered.map((event) => (
                <div key={event.id} className="relative pl-0 sm:pl-20">
                  <div className="hidden sm:flex absolute left-0 top-1 w-16 h-8 items-center justify-end">
                    <span className="text-sm font-bold font-display text-text-muted whitespace-nowrap">
                      {event.event_year || event.event_date || ""}
                    </span>
                  </div>
                  <div className="hidden sm:flex absolute left-6 top-2 w-4 h-4 rounded-full bg-primary border-2 border-bg items-center justify-center">
                    <span className="text-xs">{eventTypeIcons[event.event_type] || "📅"}</span>
                  </div>
                  <div className="rounded-xl bg-bg-card border border-border p-6 hover:shadow-md transition-all">
                    <div className="flex items-center gap-3 mb-3">
                      <span className="sm:hidden text-xs text-text-muted">{event.event_year || event.event_date || ""}</span>
                      <span className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium capitalize">
                        {event.event_type}
                      </span>
                    </div>
                    <h3 className="text-lg font-bold font-display text-text mb-2">{event.title}</h3>
                    {event.description && (
                      <p className="text-sm text-text-secondary leading-relaxed">{event.description}</p>
                    )}
                    {event.photos && event.photos.length > 0 && (
                      <div className="flex gap-2 mt-3">
                        {event.photos.slice(0, 3).map((photo, i) => (
                          <img key={i} src={photo} alt="" className="w-20 h-20 object-cover rounded-lg" />
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
