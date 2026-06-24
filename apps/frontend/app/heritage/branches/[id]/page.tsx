"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useParams } from "next/navigation";
import { useAuthStore } from "../../../../stores/auth";
import { familyService } from "../../../../services/family";
import type {
  Family, FamilyBranch, BranchMember, BranchTimelineEvent,
  BranchMigration, BranchAchievement, BranchMedia, BranchDocument,
  BranchHeritageScore, BranchDashboard,
} from "../../../../types";

const STATUS_STYLES: Record<string, string> = {
  active: "bg-green-100 text-green-700",
  inactive: "bg-gray-100 text-gray-500",
  dormant: "bg-yellow-100 text-yellow-700",
  merged: "bg-purple-100 text-purple-700",
};

type TabName = "overview" | "members" | "timeline" | "migrations" | "achievements" | "media" | "documents" | "heritage";

export default function BranchDetailPage() {
  const router = useRouter();
  const params = useParams();
  const branchId = params?.id as string;
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [branch, setBranch] = useState<FamilyBranch | null>(null);
  const [dashboard, setDashboard] = useState<BranchDashboard | null>(null);
  const [members, setMembers] = useState<BranchMember[]>([]);
  const [timeline, setTimeline] = useState<BranchTimelineEvent[]>([]);
  const [migrations, setMigrations] = useState<BranchMigration[]>([]);
  const [achievements, setAchievements] = useState<BranchAchievement[]>([]);
  const [media, setMedia] = useState<BranchMedia[]>([]);
  const [documents, setDocuments] = useState<BranchDocument[]>([]);
  const [heritageScore, setHeritageScore] = useState<BranchHeritageScore | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<TabName>("overview");
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [newMemberId, setNewMemberId] = useState("");
  const [newMemberRole, setNewMemberRole] = useState("");
  const [newTimelineTitle, setNewTimelineTitle] = useState("");
  const [newTimelineYear, setNewTimelineYear] = useState("");
  const [newTimelineType, setNewTimelineType] = useState("milestone");
  const [newTimelineDesc, setNewTimelineDesc] = useState("");
  const [newMigrationFrom, setNewMigrationFrom] = useState("");
  const [newMigrationTo, setNewMigrationTo] = useState("");
  const [newMigrationYear, setNewMigrationYear] = useState("");
  const [newAchievementTitle, setNewAchievementTitle] = useState("");
  const [newAchievementType, setNewAchievementType] = useState("");
  const [newAchievementYear, setNewAchievementYear] = useState("");
  const [newMediaUrl, setNewMediaUrl] = useState("");
  const [newMediaType, setNewMediaType] = useState("photo");
  const [newDocTitle, setNewDocTitle] = useState("");
  const [newDocType, setNewDocType] = useState("");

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
    if (!activeFamilyId || !branchId) return;
    setLoading(true);
    Promise.all([
      familyService.getBranch(activeFamilyId, branchId),
      familyService.getBranchDashboard(activeFamilyId, branchId),
      familyService.getBranchMembers(activeFamilyId, branchId),
      familyService.getBranchTimeline(activeFamilyId, branchId),
      familyService.getBranchMigrations(activeFamilyId, branchId),
      familyService.getBranchAchievements(activeFamilyId, branchId),
      familyService.getBranchMedia(activeFamilyId, branchId),
      familyService.getBranchDocuments(activeFamilyId, branchId),
      familyService.getBranchHeritageScore(activeFamilyId, branchId),
    ])
      .then(([b, d, m, t, mig, a, med, doc, hs]) => {
        setBranch(b); setDashboard(d); setMembers(m);
        setTimeline(t); setMigrations(mig); setAchievements(a);
        setMedia(med); setDocuments(doc); setHeritageScore(hs);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId, branchId]);

  const addMember = async () => {
    if (!activeFamilyId || !newMemberId) return;
    try {
      const m = await familyService.addBranchMember(activeFamilyId, branchId, {
        member_id: newMemberId, role: newMemberRole || undefined,
      });
      setMembers([...members, m]);
      setNewMemberId(""); setNewMemberRole("");
    } catch (e) { console.error(e); }
  };

  const addTimelineEvent = async () => {
    if (!activeFamilyId || !newTimelineTitle) return;
    try {
      const e = await familyService.addBranchTimelineEvent(activeFamilyId, branchId, {
        title: newTimelineTitle, event_year: newTimelineYear ? Number(newTimelineYear) : undefined,
        event_type: newTimelineType, description: newTimelineDesc || undefined,
      });
      setTimeline([...timeline, e]);
      setNewTimelineTitle(""); setNewTimelineYear(""); setNewTimelineDesc("");
    } catch (e) { console.error(e); }
  };

  const addMigration = async () => {
    if (!activeFamilyId || !newMigrationFrom || !newMigrationTo) return;
    try {
      const m = await familyService.addBranchMigration(activeFamilyId, branchId, {
        from_location: newMigrationFrom, to_location: newMigrationTo,
        migration_year: newMigrationYear ? Number(newMigrationYear) : undefined,
      });
      setMigrations([...migrations, m]);
      setNewMigrationFrom(""); setNewMigrationTo(""); setNewMigrationYear("");
    } catch (e) { console.error(e); }
  };

  const addAchievement = async () => {
    if (!activeFamilyId || !newAchievementTitle) return;
    try {
      const a = await familyService.addBranchAchievement(activeFamilyId, branchId, {
        title: newAchievementTitle, achievement_type: newAchievementType || "milestone",
        year: newAchievementYear ? Number(newAchievementYear) : undefined,
      });
      setAchievements([...achievements, a]);
      setNewAchievementTitle(""); setNewAchievementType(""); setNewAchievementYear("");
    } catch (e) { console.error(e); }
  };

  const addMedia = async () => {
    if (!activeFamilyId || !newMediaUrl) return;
    try {
      const m = await familyService.addBranchMedia(activeFamilyId, branchId, {
        file_url: newMediaUrl, media_type: newMediaType,
      });
      setMedia([...media, m]);
      setNewMediaUrl(""); setNewMediaType("photo");
    } catch (e) { console.error(e); }
  };

  const addDocument = async () => {
    if (!activeFamilyId || !newDocTitle) return;
    try {
      const d = await familyService.addBranchDocument(activeFamilyId, branchId, {
        title: newDocTitle, document_type: newDocType || "other",
      });
      setDocuments([...documents, d]);
      setNewDocTitle(""); setNewDocType("");
    } catch (e) { console.error(e); }
  };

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

  if (!branch) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <p className="text-text-muted">Branch not found.</p>
          <Link href="/heritage/branches" className="text-primary text-sm">&larr; Back to Branches</Link>
        </div>
      </div>
    );
  }

  const tabs: { key: TabName; label: string; count?: number }[] = [
    { key: "overview", label: "Overview" },
    { key: "members", label: "Members", count: members.length },
    { key: "timeline", label: "Timeline", count: timeline.length },
    { key: "migrations", label: "Migrations", count: migrations.length },
    { key: "achievements", label: "Achievements", count: achievements.length },
    { key: "media", label: "Media", count: media.length },
    { key: "documents", label: "Documents", count: documents.length },
    { key: "heritage", label: "Heritage Score" },
  ];

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/heritage/branches" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Branches</Link>

        <div className="flex items-start gap-4 mb-8">
          <div className="w-16 h-16 rounded-xl bg-primary/10 text-primary flex items-center justify-center text-2xl font-bold shrink-0">
            {branch.branch_name.charAt(0)}
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-3">
              <h1 className="text-3xl font-bold font-display text-text">{branch.branch_name}</h1>
              <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${STATUS_STYLES[branch.status] || "bg-gray-100 text-gray-600"}`}>
                {branch.status}
              </span>
            </div>
            {branch.parent_branch_name && (
              <p className="text-sm text-text-secondary mt-1">Sub-branch of {branch.parent_branch_name}</p>
            )}
            <div className="flex items-center gap-4 mt-2 text-sm text-text-muted">
              {branch.location && <span>📍 {branch.location}</span>}
              {branch.founding_date && <span>📅 Founded {branch.founding_date}</span>}
              {branch.founder_name && <span>👤 Founder: {branch.founder_name}</span>}
              <span>🌿 {branch.child_count} sub-branches</span>
            </div>
          </div>
        </div>

        <div className="flex gap-1 mb-8 border-b border-border overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 -mb-[1px] whitespace-nowrap ${
                activeTab === tab.key
                  ? "border-primary text-primary"
                  : "border-transparent text-text-secondary hover:text-text"
              }`}
            >
              {tab.label}
              {tab.count !== undefined && (
                <span className="ml-1.5 px-1.5 py-0.5 rounded-full bg-charcoal/10 text-xs">{tab.count}</span>
              )}
            </button>
          ))}
        </div>

        {activeTab === "overview" && (
          <div className="space-y-6">
            {branch.description && (
              <div className="rounded-xl border border-border bg-bg-card p-6">
                <h2 className="font-bold font-display text-text mb-2">Description</h2>
                <p className="text-text-secondary">{branch.description}</p>
              </div>
            )}
            {branch.branch_story && (
              <div className="rounded-xl border border-border bg-bg-card p-6">
                <h2 className="font-bold font-display text-text mb-2">Branch Story</h2>
                <p className="text-text-secondary whitespace-pre-wrap">{branch.branch_story}</p>
              </div>
            )}
            {dashboard && (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[
                  { label: "Members", value: dashboard.member_count, icon: "👥" },
                  { label: "Timeline Events", value: dashboard.timeline_count, icon: "📅" },
                  { label: "Migrations", value: dashboard.migration_count, icon: "🚚" },
                  { label: "Achievements", value: dashboard.achievement_count, icon: "🏆" },
                  { label: "Media Items", value: dashboard.media_count, icon: "🖼" },
                  { label: "Documents", value: dashboard.document_count, icon: "📄" },
                  { label: "Heritage Score", value: dashboard.total_score, icon: "⭐" },
                  { label: "Sub-branches", value: branch.child_count, icon: "🌿" },
                ].map((stat) => (
                  <div key={stat.label} className="rounded-xl border border-border bg-bg-card p-4 text-center">
                    <div className="text-2xl mb-1">{stat.icon}</div>
                    <div className="text-2xl font-bold font-display text-text">{stat.value}</div>
                    <div className="text-xs text-text-muted mt-1">{stat.label}</div>
                  </div>
                ))}
              </div>
            )}
            {dashboard?.timeline_highlights && dashboard.timeline_highlights.length > 0 && (
              <div className="rounded-xl border border-border bg-bg-card p-6">
                <h2 className="font-bold font-display text-text mb-4">Timeline Highlights</h2>
                <div className="space-y-3">
                  {dashboard.timeline_highlights.map((event) => (
                    <div key={event.id} className="flex items-start gap-3">
                      <div className="w-2 h-2 mt-2 rounded-full bg-primary shrink-0" />
                      <div>
                        <span className="text-sm font-medium text-text">{event.event_year && `[${event.event_year}]`} {event.title}</span>
                        {event.description && <p className="text-xs text-text-muted">{event.description}</p>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {dashboard?.migration_summary && (
              <div className="rounded-xl border border-border bg-bg-card p-6">
                <h2 className="font-bold font-display text-text mb-2">Migration Summary</h2>
                <p className="text-sm text-text-secondary">
                  Origin: {dashboard.migration_summary.origin || "Unknown"} &rarr; Current: {dashboard.migration_summary.current || "Unknown"}
                </p>
                <p className="text-xs text-text-muted mt-1">{dashboard.migration_summary.total_migrations} total migrations</p>
              </div>
            )}
          </div>
        )}

        {activeTab === "members" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Member</h3>
              <div className="flex gap-2">
                <input value={newMemberId} onChange={(e) => setNewMemberId(e.target.value)} placeholder="Member ID" className="flex-1 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <input value={newMemberRole} onChange={(e) => setNewMemberRole(e.target.value)} placeholder="Role (optional)" className="w-40 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <button onClick={addMember} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
            </div>
            {members.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No members in this branch yet.</p>
            ) : (
              <div className="grid gap-3">
                {members.map((m) => (
                  <div key={m.id} className="flex items-center gap-3 p-3 rounded-xl border border-border bg-bg-card">
                    <div className="w-10 h-10 rounded-full bg-primary/10 text-primary flex items-center justify-center text-sm font-bold">
                      {m.member_name?.charAt(0) || "?"}
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-text text-sm">{m.member_name || "Unknown Member"}</p>
                      {m.role && <p className="text-xs text-text-muted">{m.role}</p>}
                    </div>
                    {m.joined_date && <span className="text-xs text-text-muted">{m.joined_date}</span>}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "timeline" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Timeline Event</h3>
              <div className="grid grid-cols-2 gap-2">
                <input value={newTimelineTitle} onChange={(e) => setNewTimelineTitle(e.target.value)} placeholder="Title" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <input value={newTimelineYear} onChange={(e) => setNewTimelineYear(e.target.value)} placeholder="Year" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <select value={newTimelineType} onChange={(e) => setNewTimelineType(e.target.value)} className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm">
                  <option value="milestone">Milestone</option>
                  <option value="creation">Creation</option>
                  <option value="migration">Migration</option>
                  <option value="achievement">Achievement</option>
                  <option value="event">Event</option>
                </select>
                <button onClick={addTimelineEvent} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
              <input value={newTimelineDesc} onChange={(e) => setNewTimelineDesc(e.target.value)} placeholder="Description (optional)" className="w-full mt-2 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
            </div>
            {timeline.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No timeline events yet.</p>
            ) : (
              <div className="relative pl-6 space-y-4">
                {timeline.map((event) => (
                  <div key={event.id} className="relative">
                    <div className="absolute -left-6 top-1 w-3 h-3 rounded-full bg-primary border-2 border-bg" />
                    <div className="rounded-xl border border-border bg-bg-card p-4">
                      <div className="flex items-center gap-2 mb-1">
                        {event.event_year && <span className="text-xs font-bold text-primary">[{event.event_year}]</span>}
                        <span className="text-xs px-1.5 py-0.5 rounded bg-charcoal/10 text-text-muted capitalize">{event.event_type}</span>
                      </div>
                      <h4 className="font-medium text-text">{event.title}</h4>
                      {event.description && <p className="text-xs text-text-muted mt-1">{event.description}</p>}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "migrations" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Migration</h3>
              <div className="grid grid-cols-2 gap-2">
                <input value={newMigrationFrom} onChange={(e) => setNewMigrationFrom(e.target.value)} placeholder="From location" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <input value={newMigrationTo} onChange={(e) => setNewMigrationTo(e.target.value)} placeholder="To location" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <input value={newMigrationYear} onChange={(e) => setNewMigrationYear(e.target.value)} placeholder="Year" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <button onClick={addMigration} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
            </div>
            {migrations.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No migrations recorded.</p>
            ) : (
              <div className="grid gap-3">
                {migrations.map((m) => (
                  <div key={m.id} className="rounded-xl border border-border bg-bg-card p-4">
                    <div className="flex items-center gap-2">
                      <span className="text-lg">🚚</span>
                      <span className="font-medium text-text">{m.from_location}</span>
                      <span className="text-text-muted">&rarr;</span>
                      <span className="font-medium text-text">{m.to_location}</span>
                      {m.migration_year && <span className="text-xs text-text-muted">({m.migration_year})</span>}
                    </div>
                    {m.description && <p className="text-xs text-text-muted mt-1">{m.description}</p>}
                    <span className="text-xs text-text-muted mt-1 block capitalize">{m.migration_type}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "achievements" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Achievement</h3>
              <div className="grid grid-cols-2 gap-2">
                <input value={newAchievementTitle} onChange={(e) => setNewAchievementTitle(e.target.value)} placeholder="Title" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <input value={newAchievementYear} onChange={(e) => setNewAchievementYear(e.target.value)} placeholder="Year" className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <select value={newAchievementType} onChange={(e) => setNewAchievementType(e.target.value)} className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm">
                  <option value="">Select type...</option>
                  <option value="first_graduate">First Graduate</option>
                  <option value="first_business">First Business</option>
                  <option value="award">Award</option>
                  <option value="recognition">Recognition</option>
                  <option value="milestone">Milestone</option>
                  <option value="contribution">Contribution</option>
                </select>
                <button onClick={addAchievement} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
            </div>
            {achievements.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No achievements yet.</p>
            ) : (
              <div className="grid gap-3">
                {achievements.map((a) => (
                  <div key={a.id} className="rounded-xl border border-border bg-bg-card p-4">
                    <div className="flex items-center gap-2">
                      <span className="text-lg">🏆</span>
                      <span className="font-medium text-text">{a.title}</span>
                      {a.year && <span className="text-xs text-text-muted">({a.year})</span>}
                    </div>
                    {a.description && <p className="text-xs text-text-muted mt-1">{a.description}</p>}
                    <span className="text-xs px-1.5 py-0.5 rounded bg-charcoal/10 text-text-muted capitalize mt-1 inline-block">{a.achievement_type}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "media" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Media</h3>
              <div className="flex gap-2">
                <input value={newMediaUrl} onChange={(e) => setNewMediaUrl(e.target.value)} placeholder="File URL" className="flex-1 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <select value={newMediaType} onChange={(e) => setNewMediaType(e.target.value)} className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm">
                  <option value="photo">Photo</option>
                  <option value="video">Video</option>
                  <option value="document">Document</option>
                  <option value="audio">Audio</option>
                </select>
                <button onClick={addMedia} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
            </div>
            {media.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No media items yet.</p>
            ) : (
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                {media.map((m) => (
                  <div key={m.id} className="rounded-xl border border-border bg-bg-card overflow-hidden group">
                    <div className="h-32 bg-charcoal/5 flex items-center justify-center text-4xl">
                      {m.media_type === "photo" ? "🖼" : m.media_type === "video" ? "🎬" : m.media_type === "audio" ? "🎵" : "📄"}
                    </div>
                    <div className="p-2">
                      <p className="text-xs text-text-muted truncate">{m.file_url}</p>
                      {m.caption && <p className="text-xs text-text-secondary truncate">{m.caption}</p>}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "documents" && (
          <div className="space-y-4">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-medium text-text mb-3">Add Document</h3>
              <div className="flex gap-2">
                <input value={newDocTitle} onChange={(e) => setNewDocTitle(e.target.value)} placeholder="Title" className="flex-1 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <select value={newDocType} onChange={(e) => setNewDocType(e.target.value)} className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm">
                  <option value="">Type...</option>
                  <option value="historical">Historical</option>
                  <option value="legal">Legal</option>
                  <option value="photo">Photo</option>
                  <option value="story">Story</option>
                  <option value="other">Other</option>
                </select>
                <button onClick={addDocument} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Add</button>
              </div>
            </div>
            {documents.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No documents yet.</p>
            ) : (
              <div className="grid gap-3">
                {documents.map((d) => (
                  <div key={d.id} className="rounded-xl border border-border bg-bg-card p-4">
                    <div className="flex items-center gap-2">
                      <span className="text-lg">📄</span>
                      <span className="font-medium text-text">{d.title}</span>
                      <span className="text-xs px-1.5 py-0.5 rounded bg-charcoal/10 text-text-muted capitalize">{d.document_type}</span>
                    </div>
                    {d.description && <p className="text-xs text-text-muted mt-1">{d.description}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "heritage" && (
          <div className="space-y-6">
            {heritageScore && (
              <div className="rounded-xl border border-border bg-bg-card p-6">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-xl font-bold font-display text-text">Heritage Index</h2>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-primary">{heritageScore.total_score}</div>
                    <div className="text-xs text-text-muted">Total Score</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {[
                    { label: "Stories", value: heritageScore.stories_score, icon: "📖" },
                    { label: "Recipes", value: heritageScore.recipes_score, icon: "🍳" },
                    { label: "Events", value: heritageScore.events_score, icon: "🎉" },
                    { label: "Archives", value: heritageScore.archive_score, icon: "📦" },
                    { label: "Migrations", value: heritageScore.migration_score, icon: "🚚" },
                    { label: "Heirlooms", value: heritageScore.heirlooms_score, icon: "💎" },
                    { label: "Photos", value: heritageScore.photos_score, icon: "📸" },
                    { label: "Documents", value: heritageScore.documents_score, icon: "📄" },
                  ].map((item) => (
                    <div key={item.label} className="text-center p-3 rounded-lg bg-bg-muted">
                      <div className="text-xl mb-1">{item.icon}</div>
                      <div className="text-lg font-bold text-text">{item.value}</div>
                      <div className="text-xs text-text-muted">{item.label}</div>
                    </div>
                  ))}
                </div>
                <div className="mt-4 text-xs text-text-muted">Last calculated: {new Date(heritageScore.calculated_at).toLocaleDateString()}</div>
              </div>
            )}
            {activeFamilyId && (
              <button
                onClick={async () => {
                  if (!activeFamilyId) return;
                  const hs = await familyService.calculateBranchHeritageScore(activeFamilyId, branchId);
                  setHeritageScore(hs);
                }}
                className="px-4 py-2 bg-primary text-white rounded-lg text-sm"
              >Recalculate Heritage Score</button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
