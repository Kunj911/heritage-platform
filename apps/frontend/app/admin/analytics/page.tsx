"use client";

import React, { useEffect, useState } from "react";
import { useAnalyticsStore } from "@/stores/analytics";
import { TrendChart } from "@/components/admin/TrendChart";
import { StatTable } from "@/components/admin/StatTable";

type TabType = "users" | "content" | "moderation" | "search" | "gis" | "audit";

export default function AnalyticsPage() {
  const [activeTab, setActiveTab] = useState<TabType>("users");
  const {
    userAnalytics,
    contentAnalytics,
    moderationAnalytics,
    searchAnalytics,
    gisAnalytics,
    auditAnalytics,
    trends,
    isLoading,
    fetchUserAnalytics,
    fetchContentAnalytics,
    fetchModerationAnalytics,
    fetchSearchAnalytics,
    fetchGISAnalytics,
    fetchAuditAnalytics,
    fetchMetricTrend,
  } = useAnalyticsStore();

  useEffect(() => {
    // Load based on active tab
    if (activeTab === "users") {
      fetchUserAnalytics();
      fetchMetricTrend("total_users", "daily");
    } else if (activeTab === "content") {
      fetchContentAnalytics();
      fetchMetricTrend("published_assets", "daily");
    } else if (activeTab === "moderation") {
      fetchModerationAnalytics();
      fetchMetricTrend("pending_reviews", "daily");
    } else if (activeTab === "search") {
      fetchSearchAnalytics();
      fetchMetricTrend("search_volume", "daily");
    } else if (activeTab === "gis") {
      fetchGISAnalytics();
      fetchMetricTrend("map_views", "daily");
    } else if (activeTab === "audit") {
      fetchAuditAnalytics();
    }
  }, [activeTab]);

  const tabs: { value: TabType; label: string }[] = [
    { value: "users", label: "Users" },
    { value: "content", label: "Content" },
    { value: "moderation", label: "Moderation" },
    { value: "search", label: "Search" },
    { value: "gis", label: "GIS Platform" },
    { value: "audit", label: "Audit Trails" },
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          Domain Analytics
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          In-depth traffic reports, user interaction analytics, and database growth metrics.
        </p>
      </div>

      {/* Navigation Tabs */}
      <div className="flex border-b border-charcoal/10 dark:border-cream/10 overflow-x-auto whitespace-nowrap pb-px">
        {tabs.map((tab) => (
          <button
            key={tab.value}
            onClick={() => setActiveTab(tab.value)}
            className={`px-5 py-3 text-xs sm:text-sm font-semibold tracking-wide border-b-2 font-display transition-all duration-200 ${
              activeTab === tab.value
                ? "border-primary text-primary dark:border-cream dark:text-cream scale-[1.02]"
                : "border-transparent text-charcoal/60 dark:text-cream/60 hover:text-primary dark:hover:text-cream"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {isLoading && (
        <div className="flex justify-center py-16">
          <div className="h-8 w-8 border-3 border-secondary border-t-transparent rounded-full animate-spin"></div>
        </div>
      )}

      {!isLoading && (
        <div className="space-y-8">
          {/* TAB 1: USERS */}
          {activeTab === "users" && userAnalytics && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <TrendChart
                  title="User Growth (Active Snapshots)"
                  metricName="total_users"
                  points={trends["total_users"]?.points || []}
                  type="line"
                />

                <div className="grid grid-cols-2 gap-4">
                  <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50 font-display">
                      New Today
                    </p>
                    <h5 className="text-xl font-bold text-primary dark:text-cream mt-1">
                      {userAnalytics.new_users_today}
                    </h5>
                  </div>
                  <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50 font-display">
                      New This Week
                    </p>
                    <h5 className="text-xl font-bold text-primary dark:text-cream mt-1">
                      {userAnalytics.new_users_week}
                    </h5>
                  </div>
                </div>
              </div>

              <div className="space-y-6">
                <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                  <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                    Role Distribution
                  </h4>
                  <div className="space-y-3">
                    {Object.entries(userAnalytics.role_distribution).map(([role, count]) => (
                      <div key={role} className="flex justify-between items-center text-xs">
                        <span className="font-semibold text-charcoal/70 dark:text-cream/70">
                          {role}
                        </span>
                        <span className="px-2 py-0.5 bg-secondary/15 text-secondary border border-secondary/25 rounded font-mono font-bold">
                          {count}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 2: CONTENT */}
          {activeTab === "content" && contentAnalytics && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <TrendChart
                  title="Monuments Published Trends"
                  metricName="published_assets"
                  points={trends["published_assets"]?.points || []}
                  type="line"
                />

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="p-3.5 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                      Total Assets
                    </p>
                    <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
                      {contentAnalytics.total_assets}
                    </h5>
                  </div>
                  <div className="p-3.5 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                      Published
                    </p>
                    <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
                      {contentAnalytics.published_assets}
                    </h5>
                  </div>
                  <div className="p-3.5 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                      Drafts
                    </p>
                    <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
                      {contentAnalytics.draft_assets}
                    </h5>
                  </div>
                  <div className="p-3.5 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                    <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                      Submissions
                    </p>
                    <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
                      {contentAnalytics.contributions_submitted}
                    </h5>
                  </div>
                </div>
              </div>

              <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                  Content Distribution
                </h4>
                <div className="space-y-3">
                  {Object.entries(contentAnalytics.content_by_type).map(([status, count]) => (
                    <div key={status} className="flex justify-between items-center text-xs">
                      <span className="font-semibold text-charcoal/70 dark:text-cream/70 uppercase">
                        {status}
                      </span>
                      <span className="px-2 py-0.5 bg-primary/10 text-primary border border-primary/20 rounded font-mono font-bold">
                        {count}
                      </span>
                    </div>
                  ))}
                  <div className="pt-2 border-t border-charcoal/10 dark:border-cream/10 flex justify-between items-center text-xs">
                    <span className="font-semibold text-charcoal/70 dark:text-cream/70">
                      Media Uploads
                    </span>
                    <span className="px-2 py-0.5 bg-accent/15 text-accent border border-accent/25 rounded font-mono font-bold">
                      {contentAnalytics.media_uploaded}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: MODERATION */}
          {activeTab === "moderation" && moderationAnalytics && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <TrendChart
                  title="Pending Review Backlog"
                  metricName="pending_reviews"
                  points={trends["pending_reviews"]?.points || []}
                  type="bar"
                />
              </div>

              <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                  Moderator Performance
                </h4>
                <div className="space-y-4">
                  <div className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold">
                      <span>Approval Rate</span>
                      <span>{moderationAnalytics.approval_rate_percent}%</span>
                    </div>
                    <div className="w-full bg-charcoal/10 dark:bg-cream/10 h-1.5 rounded-full overflow-hidden">
                      <div
                        className="bg-accent h-full rounded-full"
                        style={{ width: `${moderationAnalytics.approval_rate_percent}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold">
                      <span>Rejection Rate</span>
                      <span>{moderationAnalytics.rejection_rate_percent}%</span>
                    </div>
                    <div className="w-full bg-charcoal/10 dark:bg-cream/10 h-1.5 rounded-full overflow-hidden">
                      <div
                        className="bg-alert h-full rounded-full"
                        style={{ width: `${moderationAnalytics.rejection_rate_percent}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="pt-2 border-t border-charcoal/10 dark:border-cream/10 space-y-2 text-xs">
                    <div className="flex justify-between">
                      <span className="text-charcoal/60 dark:text-cream/60">Avg. Review Duration</span>
                      <span className="font-bold">{moderationAnalytics.avg_review_time_hours} hrs</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-charcoal/60 dark:text-cream/60">Weekly Throughput</span>
                      <span className="font-bold">{moderationAnalytics.publication_throughput_week} assets</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: SEARCH */}
          {activeTab === "search" && searchAnalytics && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <TrendChart
                title="Search Query Volume"
                metricName="search_volume"
                points={trends["search_volume"]?.points || []}
                type="line"
              />

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                  <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                    Popular Queries
                  </h4>
                  <div className="space-y-3">
                    {searchAnalytics.popular_queries.length === 0 ? (
                      <p className="text-xs text-charcoal/40 dark:text-cream/40">No records today</p>
                    ) : (
                      searchAnalytics.popular_queries.map((q, idx) => (
                        <div key={idx} className="flex justify-between items-center text-xs">
                          <span className="font-semibold text-charcoal/70 dark:text-cream/70 italic">
                            {`"${q.query}"`}
                          </span>
                          <span className="text-secondary font-mono font-bold">{q.count} searches</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                  <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-alert dark:text-alert/90">
                    Failed Queries (Zero Results)
                  </h4>
                  <div className="space-y-3">
                    {searchAnalytics.no_result_queries.length === 0 ? (
                      <p className="text-xs text-charcoal/40 dark:text-cream/40">No failed queries today</p>
                    ) : (
                      searchAnalytics.no_result_queries.map((q, idx) => (
                        <div key={idx} className="flex justify-between items-center text-xs">
                          <span className="font-semibold text-charcoal/70 dark:text-cream/70 italic">
                            {`"${q.query}"`}
                          </span>
                          <span className="text-alert font-mono font-bold">{q.count} fails</span>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 5: GIS PLATFORM */}
          {activeTab === "gis" && gisAnalytics && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <TrendChart
                  title="Geospatial Map Views"
                  metricName="map_views"
                  points={trends["map_views"]?.points || []}
                  type="line"
                />
              </div>

              <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
                <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                  GIS Interactions & Layer Usage
                </h4>
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-4 text-center">
                    <div className="p-3 bg-secondary/10 rounded">
                      <p className="text-[10px] text-charcoal/65 dark:text-cream/65 uppercase tracking-wider">
                        Nearby Searches
                      </p>
                      <h5 className="text-lg font-bold text-secondary">{gisAnalytics.nearby_searches}</h5>
                    </div>
                    <div className="p-3 bg-primary/10 rounded">
                      <p className="text-[10px] text-charcoal/65 dark:text-cream/65 uppercase tracking-wider">
                        Radius Queries
                      </p>
                      <h5 className="text-lg font-bold text-primary">{gisAnalytics.radius_searches}</h5>
                    </div>
                  </div>

                  <div className="space-y-3 pt-2">
                    <p className="text-xs font-semibold text-charcoal/85 dark:text-cream/85 uppercase">
                      Layer Views Share
                    </p>
                    {Object.entries(gisAnalytics.layer_usage).map(([layer, views]) => (
                      <div key={layer} className="flex justify-between items-center text-xs">
                        <span className="text-charcoal/70 dark:text-cream/70 uppercase">{layer}</span>
                        <span className="font-bold">{views} views</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 6: AUDIT TRAILS */}
          {activeTab === "audit" && auditAnalytics && (
            <div className="space-y-6">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                  <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                    User Actions (Today)
                  </p>
                  <h5 className="text-xl font-bold mt-1">{auditAnalytics.user_actions_today}</h5>
                </div>
                <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                  <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                    Admin Actions (Today)
                  </p>
                  <h5 className="text-xl font-bold mt-1 text-primary">{auditAnalytics.admin_actions_today}</h5>
                </div>
                <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                  <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                    Role Updates (Week)
                  </p>
                  <h5 className="text-xl font-bold mt-1">{auditAnalytics.permission_changes_week}</h5>
                </div>
                <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5">
                  <p className="text-[11px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
                    Publications (Week)
                  </p>
                  <h5 className="text-xl font-bold mt-1 text-accent">{auditAnalytics.publication_actions_week}</h5>
                </div>
              </div>

              <StatTable
                title="Recent Security & System Events"
                data={auditAnalytics.recent_events}
                columns={[
                  { header: "Event ID", accessorKey: "id", className: "font-mono" },
                  { header: "Action Type", accessorKey: "event_type", className: "uppercase font-semibold text-primary" },
                  { header: "Initiated By (User ID)", accessorKey: (row) => row.user_id || "Anonymous/System", className: "font-mono text-xs" },
                  { header: "Timestamp", accessorKey: (row) => new Date(row.created_at).toLocaleString() },
                ]}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
