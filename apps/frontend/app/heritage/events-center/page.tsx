"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type { Family, FamilyEventExtended, EventCenter } from "../../../types";

const EVENT_TYPE_ICONS: Record<string, string> = {
  family_reunion: "🤝", wedding: "💍", birthday: "🎂", anniversary: "🎊",
  religious: "🕯", festival_gathering: "🎉", community_event: "👥",
  business_celebration: "🏢", memorial_service: "🕊", custom: "📌",
};

const STATUS_STYLES: Record<string, string> = {
  planned: "bg-blue-100 text-blue-700",
  ongoing: "bg-green-100 text-green-700",
  completed: "bg-gray-100 text-gray-500",
  cancelled: "bg-red-100 text-red-600",
};

export default function EventsCenterPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [center, setCenter] = useState<EventCenter | null>(null);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>("upcoming");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<FamilyEventExtended[]>([]);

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
    familyService.getEventCenter(activeFamilyId)
      .then(setCenter)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  useEffect(() => {
    if (!activeFamilyId || !searchQuery.trim()) { setSearchResults([]); return; }
    const timer = setTimeout(() => {
      familyService.searchEvents(activeFamilyId, searchQuery).then(setSearchResults).catch(() => {});
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery, activeFamilyId]);

  const tabs = ["upcoming", "ongoing", "past", "reunions"];
  const tabLabels: Record<string, string> = { upcoming: "Upcoming", ongoing: "Ongoing", past: "Past", reunions: "Reunions" };

  const getDisplayEvents = () => {
    if (searchQuery.trim() && searchResults.length > 0) return searchResults;
    if (!center) return [];
    if (activeTab === "upcoming") return center.upcoming;
    if (activeTab === "ongoing") return center.ongoing;
    if (activeTab === "past") return center.past;
    if (activeTab === "reunions") return center.reunions;
    return [];
  };

  const displayEvents = getDisplayEvents();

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
            <h1 className="text-3xl font-bold font-display text-text">Events Center</h1>
            <p className="text-text-secondary mt-1">{center?.total || 0} events in {families[0]?.name || "your family"}</p>
          </div>
          <Link
            href="/heritage/events/new"
            className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors text-sm font-medium"
          >
            + New Event
          </Link>
        </div>

        <div className="mb-6">
          <input
            type="text"
            placeholder="Search events, locations, descriptions..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full max-w-md px-4 py-2 rounded-lg border border-border bg-bg-card text-text placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-primary/30 text-sm"
          />
        </div>

        <div className="flex gap-1 mb-8 border-b border-border">
          {tabs.map((tab) => (
            <button
              key={tab}
              onClick={() => { setActiveTab(tab); setSearchQuery(""); }}
              className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 -mb-[1px] ${
                activeTab === tab
                  ? "border-primary text-primary"
                  : "border-transparent text-text-secondary hover:text-text"
              }`}
            >
              {tabLabels[tab]}
              {center && (
                <span className="ml-1.5 px-1.5 py-0.5 rounded-full bg-charcoal/10 text-xs">
                  {tab === "upcoming" ? center.upcoming.length :
                   tab === "ongoing" ? center.ongoing.length :
                   tab === "past" ? center.past.length :
                   center.reunions.length}
                </span>
              )}
            </button>
          ))}
        </div>

        {displayEvents.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-5xl mb-4">📅</div>
            <p className="text-text-muted text-sm">
              {searchQuery.trim() ? "No events match your search." : `No ${tabLabels[activeTab].toLowerCase()} events. Create one!`}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {displayEvents.map((event) => (
              <Link
                key={event.id}
                href={`/heritage/events/${event.id}`}
                className="rounded-xl border border-border bg-bg-card hover:shadow-md transition-all overflow-hidden group"
              >
                {event.cover_image && (
                  <div className="h-32 bg-charcoal/5 overflow-hidden">
                    <img src={event.cover_image} alt="" className="w-full h-full object-cover group-hover:scale-105 transition-transform" />
                  </div>
                )}
                <div className="p-5">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-xl">{EVENT_TYPE_ICONS[event.event_type] || "📌"}</span>
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[event.status] || "bg-gray-100 text-gray-600"}`}>
                      {event.status}
                    </span>
                    {event.is_reunion && (
                      <span className="px-2 py-0.5 rounded-full bg-purple-100 text-purple-700 text-xs font-medium">Reunion</span>
                    )}
                  </div>
                  <h3 className="text-lg font-bold font-display text-text group-hover:text-primary transition-colors">{event.title}</h3>
                  <p className="text-sm text-text-secondary mt-1 line-clamp-2">{event.description}</p>
                  <div className="flex items-center gap-3 mt-3 text-xs text-text-muted">
                    {event.event_year && <span>{event.event_year}</span>}
                    {event.location && <span>{event.location}</span>}
                    {event.event_date && <span>{event.event_date}</span>}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
