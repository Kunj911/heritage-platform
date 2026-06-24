"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useParams } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type {
  Family, EventDetail, EventGuest, EventDiscussion,
  EventTask, EventBudgetItem, EventMedia, EventAnnouncement,
  BranchParticipation, EventArchive,
} from "../../../../types";

const TYPE_ICONS: Record<string, string> = {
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

type TabName = "overview" | "guests" | "tasks" | "budget" | "media" | "discussions" | "announcements" | "branches";

export default function EventDetailPage() {
  const router = useRouter();
  const params = useParams();
  const eventId = params?.id as string;
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [detail, setDetail] = useState<EventDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<TabName>("overview");
  const [commentText, setCommentText] = useState("");
  const [newTask, setNewTask] = useState({ title: "", assignee_id: "", status: "pending" });
  const [newBudgetItem, setNewBudgetItem] = useState({ category: "", description: "", amount: 0, paid_by: "" });
  const [newAnnouncement, setNewAnnouncement] = useState({ title: "", content: "" });
  const [newMedia, setNewMedia] = useState({ media_type: "photo", file_url: "", caption: "" });
  const [families, setFamilies] = useState<Family[]>([]);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) router.push("/login");
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated) return;
    familyService.getFamilies().then(setFamilies).catch(() => {});
  }, [isAuthenticated]);

  useEffect(() => {
    if (!eventId) return;
    setLoading(true);
    familyService.getEventDetail(eventId)
      .then(setDetail)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [eventId]);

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

  if (!detail) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <p className="text-text-muted">Event not found.</p>
          <Link href="/heritage/events-center" className="text-primary text-sm">&larr; Back to Events Center</Link>
        </div>
      </div>
    );
  }

  const { event } = detail;

  const tabs: { key: TabName; label: string; count?: number }[] = [
    { key: "overview", label: "Overview" },
    { key: "guests", label: "Guests", count: detail.guests.length },
    { key: "tasks", label: "Tasks", count: detail.tasks.length },
    { key: "budget", label: "Budget", count: detail.budget_items.length },
    { key: "media", label: "Media", count: detail.media_items.length },
    { key: "discussions", label: "Discussions", count: detail.discussions.length },
    { key: "announcements", label: "Announcements", count: detail.announcements.length },
    { key: "branches", label: "Branches", count: detail.branch_participations.length },
  ];

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/heritage/events-center" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Events Center</Link>

        <div className="rounded-xl border border-border bg-bg-card overflow-hidden mb-8">
          {event.cover_image && (
            <div className="h-48 bg-charcoal/5">
              <img src={event.cover_image} alt="" className="w-full h-full object-cover" />
            </div>
          )}
          <div className="p-6">
            <div className="flex items-center gap-3 mb-3">
              <span className="text-3xl">{TYPE_ICONS[event.event_type] || "📌"}</span>
              <div>
                <h1 className="text-2xl font-bold font-display text-text">{event.title}</h1>
                <div className="flex items-center gap-2 mt-1">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[event.status] || ""}`}>{event.status}</span>
                  <span className="text-xs text-text-muted capitalize">{event.event_type.replace(/_/g, " ")}</span>
                  {event.is_reunion && <span className="px-2 py-0.5 rounded-full bg-purple-100 text-purple-700 text-xs font-medium">Reunion</span>}
                </div>
              </div>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4 text-sm">
              {event.event_year && <div><span className="text-text-muted">Year</span><p className="font-medium text-text">{event.event_year}</p></div>}
              {event.event_date && <div><span className="text-text-muted">Date</span><p className="font-medium text-text">{event.event_date}</p></div>}
              {event.location && <div><span className="text-text-muted">Location</span><p className="font-medium text-text">{event.location}</p></div>}
              {event.budget_total != null && <div><span className="text-text-muted">Budget</span><p className="font-medium text-text">Rs.{event.budget_total.toLocaleString()}</p></div>}
            </div>
            {event.description && <p className="text-text-secondary mt-4 leading-relaxed">{event.description}</p>}
          </div>
        </div>

        <div className="flex gap-1 mb-8 border-b border-border overflow-x-auto">
          {tabs.map((t) => (
            <button
              key={t.key}
              onClick={() => setActiveTab(t.key)}
              className={`whitespace-nowrap px-4 py-2.5 text-sm font-medium transition-colors border-b-2 -mb-[1px] ${
                activeTab === t.key ? "border-primary text-primary" : "border-transparent text-text-secondary hover:text-text"
              }`}
            >
              {t.label}
              {t.count != null && t.count > 0 && <span className="ml-1.5 px-1.5 py-0.5 rounded-full bg-charcoal/10 text-xs">{t.count}</span>}
            </button>
          ))}
        </div>

        {/* Overview Tab */}
        {activeTab === "overview" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="rounded-xl border border-border bg-bg-card p-5">
              <h3 className="font-bold font-display text-text mb-3">Event Details</h3>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between"><span className="text-text-muted">Type</span><span className="text-text capitalize">{event.event_type.replace(/_/g, " ")}</span></div>
                <div className="flex justify-between"><span className="text-text-muted">Status</span><span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[event.status] || ""}`}>{event.status}</span></div>
                {event.visibility && <div className="flex justify-between"><span className="text-text-muted">Visibility</span><span className="text-text">{event.visibility}</span></div>}
                {event.organizer_id && <div className="flex justify-between"><span className="text-text-muted">Organizer</span><span className="text-text">{event.organizer_id}</span></div>}
              </dl>
            </div>

            <div className="rounded-xl border border-border bg-bg-card p-5">
              <h3 className="font-bold font-display text-text mb-3">Quick Actions</h3>
              <div className="flex flex-wrap gap-2">
                <button className="px-3 py-1.5 bg-primary text-white rounded-lg text-sm hover:bg-primary/90" onClick={() => setActiveTab("guests")}>Manage Guests</button>
                <button className="px-3 py-1.5 bg-bg-muted text-text rounded-lg text-sm hover:bg-charcoal/10" onClick={() => setActiveTab("tasks")}>View Tasks</button>
                <button className="px-3 py-1.5 bg-bg-muted text-text rounded-lg text-sm hover:bg-charcoal/10" onClick={() => setActiveTab("budget")}>Budget</button>
                <button className="px-3 py-1.5 bg-bg-muted text-text rounded-lg text-sm hover:bg-charcoal/10" onClick={() => setActiveTab("media")}>Media Gallery</button>
              </div>
            </div>

            {detail.archives.length > 0 && (
              <div className="rounded-xl border border-primary/20 bg-primary/[0.02] p-5 md:col-span-2">
                <h3 className="font-bold font-display text-text mb-2">📦 Event Archived</h3>
                <p className="text-sm text-text-secondary">This event has been archived for permanent preservation.</p>
              </div>
            )}
          </div>
        )}

        {/* Guests Tab */}
        {activeTab === "guests" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Guest List ({detail.guests.length})</h3>
            </div>
            {detail.guests.length === 0 ? (
              <p className="text-text-muted text-sm">No guests invited yet.</p>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {detail.guests.map((g) => (
                  <div key={g.id} className="rounded-lg border border-border bg-bg-card p-3 flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-text">{g.member_name || g.member_id}</p>
                      <span className={`text-xs px-1.5 py-0.5 rounded-full ${
                        g.rsvp_status === "going" ? "bg-green-100 text-green-700" :
                        g.rsvp_status === "maybe" ? "bg-yellow-100 text-yellow-700" :
                        g.rsvp_status === "not_going" ? "bg-red-100 text-red-600" :
                        "bg-gray-100 text-gray-500"
                      }`}>{g.rsvp_status}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Tasks Tab */}
        {activeTab === "tasks" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Tasks ({detail.tasks.length})</h3>
            </div>
            {detail.tasks.length === 0 ? (
              <p className="text-text-muted text-sm mb-4">No tasks created yet.</p>
            ) : (
              <div className="space-y-2 mb-6">
                {detail.tasks.map((t) => (
                  <div key={t.id} className="rounded-lg border border-border bg-bg-card p-3 flex items-center justify-between">
                    <div>
                      <p className={`text-sm font-medium ${t.status === "completed" ? "line-through text-text-muted" : "text-text"}`}>{t.title}</p>
                      <span className="text-xs text-text-muted">{t.status} {t.due_date ? `• Due: ${t.due_date}` : ""}</span>
                    </div>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      t.status === "completed" ? "bg-green-100 text-green-700" :
                      t.status === "in_progress" ? "bg-blue-100 text-blue-700" :
                      "bg-gray-100 text-gray-500"
                    }`}>{t.status}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Budget Tab */}
        {activeTab === "budget" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Budget ({detail.budget_items.length} items)</h3>
            </div>
            {detail.budget_items.length === 0 ? (
              <p className="text-text-muted text-sm">No budget items recorded.</p>
            ) : (
              <div className="rounded-xl border border-border bg-bg-card overflow-hidden">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border bg-bg-muted">
                      <th className="text-left p-3 text-text-muted font-medium">Category</th>
                      <th className="text-left p-3 text-text-muted font-medium">Description</th>
                      <th className="text-right p-3 text-text-muted font-medium">Amount</th>
                      <th className="text-left p-3 text-text-muted font-medium">Paid By</th>
                    </tr>
                  </thead>
                  <tbody>
                    {detail.budget_items.map((b) => (
                      <tr key={b.id} className="border-b border-border last:border-0">
                        <td className="p-3 text-text capitalize">{b.category}</td>
                        <td className="p-3 text-text-secondary">{b.description}</td>
                        <td className="p-3 text-right font-medium text-text">Rs.{b.amount.toLocaleString()}</td>
                        <td className="p-3 text-text-secondary">{b.paid_by || "-"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Media Tab */}
        {activeTab === "media" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Media Gallery ({detail.media_items.length})</h3>
            </div>
            {detail.media_items.length === 0 ? (
              <p className="text-text-muted text-sm">No media uploaded yet.</p>
            ) : (
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
                {detail.media_items.map((m) => (
                  <div key={m.id} className="rounded-lg border border-border bg-bg-card overflow-hidden">
                    {m.media_type === "photo" ? (
                      <img src={m.file_url} alt={m.caption || ""} className="w-full h-32 object-cover" />
                    ) : (
                      <div className="w-full h-32 flex items-center justify-center bg-charcoal/5 text-3xl">
                        {m.media_type === "video" ? "🎬" : m.media_type === "document" ? "📄" : "📁"}
                      </div>
                    )}
                    {m.caption && <p className="p-2 text-xs text-text-secondary">{m.caption}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Discussions Tab */}
        {activeTab === "discussions" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Discussions ({detail.discussions.length})</h3>
            </div>
            {detail.discussions.length === 0 ? (
              <p className="text-text-muted text-sm mb-4">No discussions yet.</p>
            ) : (
              <div className="space-y-3 mb-6">
                {detail.discussions.map((d) => (
                  <div key={d.id} className="rounded-lg border border-border bg-bg-card p-4">
                    <p className="text-sm text-text">{d.content}</p>
                    <p className="text-xs text-text-muted mt-2">{d.author_name || "Unknown"} • {new Date(d.created_at).toLocaleDateString()}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Announcements Tab */}
        {activeTab === "announcements" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Announcements ({detail.announcements.length})</h3>
            </div>
            {detail.announcements.length === 0 ? (
              <p className="text-text-muted text-sm">No announcements yet.</p>
            ) : (
              <div className="space-y-3">
                {detail.announcements.map((a) => (
                  <div key={a.id} className="rounded-lg border border-primary/20 bg-primary/[0.02] p-4">
                    <h4 className="font-bold text-text text-sm">{a.title}</h4>
                    {a.content && <p className="text-sm text-text-secondary mt-1">{a.content}</p>}
                    <p className="text-xs text-text-muted mt-2">{a.created_by || "Organizer"} • {new Date(a.created_at).toLocaleDateString()}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Branches Tab */}
        {activeTab === "branches" && (
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold font-display text-text">Branch Participation</h3>
            </div>
            {detail.branch_participations.length === 0 ? (
              <p className="text-text-muted text-sm">No branch participation recorded.</p>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {detail.branch_participations.map((bp) => (
                  <div key={bp.id} className="rounded-lg border border-border bg-bg-card p-4">
                    <h4 className="font-bold text-text">{bp.branch_name || "Branch"}</h4>
                    <div className="mt-2 grid grid-cols-3 gap-2 text-center text-xs">
                      <div className="bg-bg-muted rounded p-2">
                        <p className="font-bold text-text">{bp.attendance_count}</p>
                        <p className="text-text-muted">Attending</p>
                      </div>
                      {bp.participation_pct != null && (
                        <div className="bg-bg-muted rounded p-2">
                          <p className="font-bold text-text">{bp.participation_pct}%</p>
                          <p className="text-text-muted">Participation</p>
                        </div>
                      )}
                      {bp.contribution_pct != null && (
                        <div className="bg-bg-muted rounded p-2">
                          <p className="font-bold text-text">{bp.contribution_pct}%</p>
                          <p className="text-text-muted">Contribution</p>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
