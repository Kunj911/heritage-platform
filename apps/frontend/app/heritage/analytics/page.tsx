"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../../stores/auth";
import { familyService } from "../../../services/family";
import type {
  Family, HeritageAnalytics, AnalyticsGoal, Recommendation,
  HeritageOverview, PreservationScore, MissingHeritage, BranchAnalytics,
} from "../../../types";

type TabName = "overview" | "preservation" | "missing" | "branches" | "growth" | "migration" | "events" | "traditions" | "archive" | "goals" | "recommendations";

export default function AnalyticsPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAuthStore();
  const [analytics, setAnalytics] = useState<HeritageAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [families, setFamilies] = useState<Family[]>([]);
  const [activeFamilyId, setActiveFamilyId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<TabName>("overview");
  const [goals, setGoals] = useState<AnalyticsGoal[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [newGoal, setNewGoal] = useState({ title: "", goal_type: "photos", target_value: 100, unit: "items" });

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
    Promise.all([
      familyService.getHeritageAnalytics(activeFamilyId),
      familyService.getAnalyticsGoals(activeFamilyId),
      familyService.getRecommendations(activeFamilyId),
    ])
      .then(([a, g, r]) => { setAnalytics(a); setGoals(g); setRecommendations(r); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [activeFamilyId]);

  const createGoal = async () => {
    if (!activeFamilyId || !newGoal.title) return;
    try {
      const g = await familyService.createAnalyticsGoal(activeFamilyId, newGoal);
      setGoals([g, ...goals]);
      setNewGoal({ title: "", goal_type: "photos", target_value: 100, unit: "items" });
    } catch (e) { console.error(e); }
  };

  if (loading) {
    return (
      <div className="flex-1 w-full relative">
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="animate-pulse space-y-4">
            <div className="h-6 w-64 bg-charcoal/10 rounded" />
            <div className="h-40 w-full bg-charcoal/10 rounded" />
          </div>
        </div>
      </div>
    );
  }

  const overview = analytics?.overview;
  const preservation = analytics?.preservation;
  const missing = analytics?.missing_heritage;
  const branchAnalytics = analytics?.branch_analytics;
  const growth = analytics?.growth;
  const migrationAnalytics = analytics?.migration;
  const eventAnalytics = analytics?.event_analytics;
  const traditionAnalytics = analytics?.tradition_analytics;
  const archiveHealth = analytics?.archive_health;
  const geography = analytics?.geography;
  const engagement = analytics?.member_engagement;

  const tabs: { key: TabName; label: string }[] = [
    { key: "overview", label: "Heritage Overview" },
    { key: "preservation", label: "Preservation Score" },
    { key: "missing", label: "Missing Heritage" },
    { key: "branches", label: "Branch Analytics" },
    { key: "growth", label: "Family Growth" },
    { key: "migration", label: "Migration" },
    { key: "events", label: "Events" },
    { key: "traditions", label: "Traditions" },
    { key: "archive", label: "Archive Health" },
    { key: "goals", label: "Goals" },
    { key: "recommendations", label: "Recommendations" },
  ];

  return (
    <div className="flex-1 w-full relative">
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <Link href="/" className="text-sm text-text-secondary hover:text-text mb-4 inline-block">&larr; Back to Dashboard</Link>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold font-display text-text">Heritage Analytics</h1>
            <p className="text-text-secondary mt-1">Understanding what has been preserved and what needs attention</p>
          </div>
        </div>

        <div className="flex gap-1 mb-8 border-b border-border overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 -mb-[1px] whitespace-nowrap ${
                activeTab === tab.key ? "border-primary text-primary" : "border-transparent text-text-secondary hover:text-text"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {activeTab === "overview" && overview && (
          <div className="space-y-6">
            <p className="text-sm text-text-secondary">Your family&apos;s heritage at a glance — {overview.total_members} members across {overview.total_branches} branches</p>
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
              {[
                { label: "Members", value: overview.total_members, icon: "👥" },
                { label: "Branches", value: overview.total_branches, icon: "🌿" },
                { label: "Stories", value: overview.total_stories, icon: "📖" },
                { label: "Recipes", value: overview.total_recipes, icon: "🍳" },
                { label: "Traditions", value: overview.total_traditions, icon: "🎭" },
                { label: "Events", value: overview.total_events, icon: "🎉" },
                { label: "Documents", value: overview.total_documents, icon: "📄" },
                { label: "Migrations", value: overview.total_migrations, icon: "🚚" },
                { label: "Heirlooms", value: overview.total_heirlooms, icon: "💎" },
                { label: "Businesses", value: overview.total_businesses, icon: "🏢" },
                { label: "Festivals", value: overview.total_festivals, icon: "🎊" },
                { label: "Milestones", value: overview.total_milestones, icon: "🏆" },
              ].map((s) => (
                <div key={s.label} className="rounded-xl border border-border bg-bg-card p-4 text-center hover:shadow-sm transition-shadow">
                  <div className="text-2xl mb-1">{s.icon}</div>
                  <div className="text-2xl font-bold font-display text-text">{s.value}</div>
                  <div className="text-xs text-text-muted mt-1">{s.label}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "preservation" && preservation && (
          <div className="space-y-6">
            <div className="rounded-xl border border-border bg-bg-card p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold font-display text-text">Family Preservation Index</h2>
                <div className="text-center">
                  <div className="text-4xl font-bold text-primary">{preservation.completeness_pct}%</div>
                  <div className="text-xs text-text-muted">Complete</div>
                </div>
              </div>
              <div className="w-full bg-charcoal/10 rounded-full h-3 mb-6">
                <div className="bg-primary h-3 rounded-full transition-all" style={{ width: `${Math.min(preservation.completeness_pct, 100)}%` }} />
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                {[
                  { label: "Stories", score: preservation.breakdown?.stories?.score || 0, max: 20, icon: "📖" },
                  { label: "Recipes", score: preservation.breakdown?.recipes?.score || 0, max: 15, icon: "🍳" },
                  { label: "Archives", score: preservation.breakdown?.archives?.score || 0, max: 20, icon: "📦" },
                  { label: "Traditions", score: preservation.breakdown?.traditions?.score || 0, max: 15, icon: "🎭" },
                  { label: "Events", score: preservation.breakdown?.events?.score || 0, max: 15, icon: "🎉" },
                  { label: "Migrations", score: preservation.breakdown?.migrations?.score || 0, max: 15, icon: "🚚" },
                ].map((item) => (
                  <div key={item.label} className="p-3 rounded-lg bg-bg-muted">
                    <div className="flex items-center gap-2 mb-2">
                      <span>{item.icon}</span>
                      <span className="text-sm font-medium text-text">{item.label}</span>
                    </div>
                    <div className="text-lg font-bold text-text">{item.score.toFixed(1)} <span className="text-xs text-text-muted">/ {item.max}</span></div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "missing" && missing && (
          <div className="space-y-4">
            <p className="text-sm text-text-secondary">Identifying gaps in your family&apos;s heritage preservation</p>
            <div className="grid gap-3">
              {missing.items.map((item) => (
                <div key={item.category} className="rounded-xl border border-border bg-bg-card p-4 flex items-center justify-between">
                  <div>
                    <p className="font-medium text-text">{item.description}</p>
                    <span className={`text-xs px-1.5 py-0.5 rounded capitalize ${
                      item.severity === "high" ? "bg-red-100 text-red-700" :
                      item.severity === "medium" ? "bg-yellow-100 text-yellow-700" :
                      "bg-blue-100 text-blue-700"
                    }`}>{item.severity} priority</span>
                  </div>
                  <div className="text-2xl font-bold font-display text-text">{item.count}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === "branches" && branchAnalytics && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {branchAnalytics.largest_branch && (
                <div className="rounded-xl border border-border bg-bg-card p-4">
                  <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Largest Branch</p>
                  <p className="font-bold text-text text-lg">{branchAnalytics.largest_branch.branch_name}</p>
                  <p className="text-sm text-text-secondary">{branchAnalytics.largest_branch.member_count} members</p>
                </div>
              )}
              {branchAnalytics.oldest_branch && (
                <div className="rounded-xl border border-border bg-bg-card p-4">
                  <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Oldest Branch</p>
                  <p className="font-bold text-text text-lg">{branchAnalytics.oldest_branch.branch_name}</p>
                  <p className="text-sm text-text-secondary">{branchAnalytics.oldest_branch.founding_date || "Earliest established"}</p>
                </div>
              )}
              {branchAnalytics.most_active_branch && (
                <div className="rounded-xl border border-border bg-bg-card p-4">
                  <p className="text-xs text-text-muted uppercase tracking-wider mb-1">Most Active Branch</p>
                  <p className="font-bold text-text text-lg">{branchAnalytics.most_active_branch.branch_name}</p>
                  <p className="text-sm text-text-secondary">Score: {branchAnalytics.most_active_branch.heritage_score}</p>
                </div>
              )}
            </div>
            {branchAnalytics.branches.length > 0 && (
              <div className="rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold font-display text-text mb-3">All Branches</h3>
                <div className="space-y-2">
                  {branchAnalytics.branches.map((b) => (
                    <div key={b.branch_id} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                      <Link href={`/heritage/branches/${b.branch_id}`} className="font-medium text-text hover:text-primary">{b.branch_name}</Link>
                      <div className="flex gap-4 text-sm text-text-muted">
                        <span>{b.member_count} members</span>
                        <span>Score: {b.heritage_score}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === "growth" && growth && (
          <div className="space-y-6">
            <div className="rounded-xl border border-border bg-bg-card p-6">
              <h2 className="font-bold font-display text-text mb-4">Members Per Decade</h2>
              {growth.members_per_decade.length === 0 ? (
                <p className="text-text-muted text-sm">No birth data available.</p>
              ) : (
                <div className="space-y-3">
                  {growth.members_per_decade.map((d) => {
                    const maxCount = Math.max(...growth.members_per_decade.map((x) => x.count));
                    const pct = maxCount > 0 ? (d.count / maxCount) * 100 : 0;
                    return (
                      <div key={d.decade} className="flex items-center gap-3">
                        <span className="text-sm text-text w-16 shrink-0">{d.decade}s</span>
                        <div className="flex-1 bg-charcoal/10 rounded-full h-5 overflow-hidden">
                          <div className="bg-primary h-full rounded-full transition-all" style={{ width: `${pct}%` }} />
                        </div>
                        <span className="text-sm font-medium text-text w-8 text-right">{d.count}</span>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "migration" && migrationAnalytics && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold text-text mb-2">Origin Locations</h3>
                {migrationAnalytics.origin_locations.length === 0 ? (
                  <p className="text-text-muted text-sm">None recorded</p>
                ) : (
                  <div className="flex flex-wrap gap-1">
                    {migrationAnalytics.origin_locations.map((loc) => (
                      <span key={loc} className="px-2 py-1 rounded bg-bg-muted text-xs text-text-secondary">{loc}</span>
                    ))}
                  </div>
                )}
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold text-text mb-2">Destination Locations</h3>
                {migrationAnalytics.destination_locations.length === 0 ? (
                  <p className="text-text-muted text-sm">None recorded</p>
                ) : (
                  <div className="flex flex-wrap gap-1">
                    {migrationAnalytics.destination_locations.map((loc) => (
                      <span key={loc} className="px-2 py-1 rounded bg-bg-muted text-xs text-text-secondary">{loc}</span>
                    ))}
                  </div>
                )}
              </div>
            </div>
            {migrationAnalytics.most_common_routes.length > 0 && (
              <div className="rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold text-text mb-3">Most Common Routes</h3>
                <div className="space-y-2">
                  {migrationAnalytics.most_common_routes.map((route, i) => (
                    <div key={i} className="flex items-center gap-2 text-sm">
                      <span className="text-text-secondary">{route.from_location}</span>
                      <span className="text-text-muted">&rarr;</span>
                      <span className="text-text font-medium">{route.to_location}</span>
                      <span className="text-xs text-text-muted">({route.count} migrations)</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === "events" && eventAnalytics && (
          <div className="space-y-6">
            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{eventAnalytics.total_events}</div>
                <div className="text-xs text-text-muted">Total Events</div>
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{eventAnalytics.reunion_count}</div>
                <div className="text-xs text-text-muted">Reunions</div>
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{Object.keys(eventAnalytics.events_by_type).length}</div>
                <div className="text-xs text-text-muted">Event Types</div>
              </div>
            </div>
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-bold text-text mb-3">Events by Type</h3>
              <div className="space-y-2">
                {Object.entries(eventAnalytics.events_by_type).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between py-1">
                    <span className="text-sm text-text capitalize">{type.replace(/_/g, " ")}</span>
                    <span className="text-sm font-medium text-text">{count}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "traditions" && traditionAnalytics && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
              <div className="text-3xl font-bold text-text">{traditionAnalytics.total_traditions}</div>
              <div className="text-xs text-text-muted">Total Traditions</div>
            </div>
            <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
              <div className="text-3xl font-bold text-text">{traditionAnalytics.traditions_with_media}</div>
              <div className="text-xs text-text-muted">With Media</div>
            </div>
            {Object.keys(traditionAnalytics.traditions_by_category).length > 0 && (
              <div className="md:col-span-2 rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold text-text mb-3">Traditions by Category</h3>
                <div className="space-y-2">
                  {Object.entries(traditionAnalytics.traditions_by_category).map(([cat, count]) => (
                    <div key={cat} className="flex items-center justify-between py-1">
                      <span className="text-sm text-text capitalize">{cat}</span>
                      <span className="text-sm font-medium text-text">{count}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === "archive" && archiveHealth && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{archiveHealth.total_documents}</div>
                <div className="text-xs text-text-muted">Total Documents</div>
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{archiveHealth.tagged_records}</div>
                <div className="text-xs text-text-muted">Tagged</div>
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{archiveHealth.documents_missing_metadata}</div>
                <div className="text-xs text-text-muted">Missing Tags</div>
              </div>
              <div className="rounded-xl border border-border bg-bg-card p-4 text-center">
                <div className="text-2xl font-bold text-text">{archiveHealth.completeness_pct}%</div>
                <div className="text-xs text-text-muted">Complete</div>
              </div>
            </div>
            {Object.keys(archiveHealth.documents_by_type).length > 0 && (
              <div className="rounded-xl border border-border bg-bg-card p-4">
                <h3 className="font-bold text-text mb-3">Documents by Type</h3>
                <div className="space-y-2">
                  {Object.entries(archiveHealth.documents_by_type).map(([type, count]) => (
                    <div key={type} className="flex items-center justify-between py-1">
                      <span className="text-sm text-text capitalize">{type}</span>
                      <span className="text-sm font-medium text-text">{count}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === "goals" && (
          <div className="space-y-6">
            <div className="rounded-xl border border-border bg-bg-card p-4">
              <h3 className="font-bold text-text mb-3">Create Preservation Goal</h3>
              <div className="flex gap-2">
                <input value={newGoal.title} onChange={(e) => setNewGoal({ ...newGoal, title: e.target.value })}
                  placeholder="Goal title" className="flex-1 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <select value={newGoal.goal_type} onChange={(e) => setNewGoal({ ...newGoal, goal_type: e.target.value })}
                  className="px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm">
                  <option value="photos">Photos</option>
                  <option value="stories">Stories</option>
                  <option value="recipes">Recipes</option>
                  <option value="documents">Documents</option>
                  <option value="branches">Branches</option>
                </select>
                <input value={newGoal.target_value} onChange={(e) => setNewGoal({ ...newGoal, target_value: Number(e.target.value) })}
                  type="number" className="w-20 px-3 py-2 rounded-lg border border-border bg-bg text-text text-sm" />
                <button onClick={createGoal} className="px-4 py-2 bg-primary text-white rounded-lg text-sm">Set Goal</button>
              </div>
            </div>
            {goals.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No preservation goals set yet. Create your first goal above.</p>
            ) : (
              <div className="space-y-3">
                {goals.map((goal) => (
                  <div key={goal.id} className="rounded-xl border border-border bg-bg-card p-4">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium text-text">{goal.title}</h4>
                      <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${
                        goal.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"
                      }`}>{goal.status}</span>
                    </div>
                    <div className="w-full bg-charcoal/10 rounded-full h-2 mb-1">
                      <div className="bg-primary h-2 rounded-full transition-all" style={{ width: `${Math.min(goal.progress_pct, 100)}%` }} />
                    </div>
                    <div className="flex items-center justify-between text-xs text-text-muted">
                      <span>{goal.current_value} / {goal.target_value} {goal.unit || "items"}</span>
                      <span>{goal.progress_pct}%</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "recommendations" && (
          <div className="space-y-4">
            <p className="text-sm text-text-secondary">Rule-based recommendations to help preserve your family heritage</p>
            {recommendations.length === 0 ? (
              <p className="text-text-muted text-sm py-8 text-center">No recommendations at this time. Your heritage is well preserved!</p>
            ) : (
              recommendations.map((rec) => (
                <div key={rec.id} className="rounded-xl border border-border bg-bg-card p-4">
                  <div className="flex items-start gap-3">
                    <span className={`text-lg mt-0.5 ${
                      rec.priority === "high" ? "text-red-500" : rec.priority === "medium" ? "text-yellow-500" : "text-blue-500"
                    }`}>
                      {rec.priority === "high" ? "🔴" : rec.priority === "medium" ? "🟡" : "🔵"}
                    </span>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <h4 className="font-medium text-text">{rec.title}</h4>
                        <span className={`text-xs px-1.5 py-0.5 rounded capitalize ${
                          rec.priority === "high" ? "bg-red-100 text-red-700" :
                          rec.priority === "medium" ? "bg-yellow-100 text-yellow-700" :
                          "bg-blue-100 text-blue-700"
                        }`}>{rec.priority}</span>
                      </div>
                      {rec.description && <p className="text-xs text-text-secondary mt-1">{rec.description}</p>}
                      <span className="text-xs text-text-muted mt-1 block capitalize">Category: {rec.category}</span>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
}
