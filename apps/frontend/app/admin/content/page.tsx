"use client";

import React, { useEffect, useState } from "react";
import { useAnalyticsStore } from "@/stores/analytics";
import { StatTable } from "@/components/admin/StatTable";
import Link from "next/link";

export default function ContentManagementPage() {
  const { contentAnalytics, isLoading, fetchContentAnalytics } = useAnalyticsStore();
  const [search, setSearch] = useState("");
  const [filterType, setFilterType] = useState("");

  useEffect(() => {
    fetchContentAnalytics();
  }, []);

  // In a real application, we would call a dedicated list assets endpoint.
  // Here we mock/derive data representation from the store's summary.
  const mockAssets = [
    {
      id: "a1",
      title: "Red Fort Delhi",
      heritage_type: "tangible",
      category: "Monument",
      status: "published",
      created_at: "2026-05-01T10:00:00Z",
    },
    {
      id: "a2",
      title: "Diwali Festivities",
      heritage_type: "intangible",
      category: "Tradition",
      status: "published",
      created_at: "2026-05-15T12:30:00Z",
    },
    {
      id: "a3",
      title: "Ancient Shiva Temple",
      heritage_type: "tangible",
      category: "Temple",
      status: "draft",
      created_at: "2026-06-02T14:45:00Z",
    },
    {
      id: "a4",
      title: "Rajasthani Folklore Songs",
      heritage_type: "intangible",
      category: "Music",
      status: "under_review",
      created_at: "2026-06-08T09:15:00Z",
    },
  ];

  const filteredAssets = mockAssets.filter((asset) => {
    const matchesSearch = asset.title.toLowerCase().includes(search.toLowerCase());
    const matchesType = filterType ? asset.heritage_type === filterType : true;
    return matchesSearch && matchesType;
  });

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          Registry Content Directory
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          Oversight and management of published assets, pending contributions, and draft items.
        </p>
      </div>

      {/* Overview Cards */}
      {contentAnalytics && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 text-center">
            <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
              Total Assets
            </p>
            <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
              {contentAnalytics.total_assets}
            </h5>
          </div>
          <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 text-center">
            <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
              Published
            </p>
            <h5 className="text-lg font-bold text-accent mt-1">
              {contentAnalytics.published_assets}
            </h5>
          </div>
          <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 text-center">
            <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
              Drafts
            </p>
            <h5 className="text-lg font-bold text-secondary mt-1">
              {contentAnalytics.draft_assets}
            </h5>
          </div>
          <div className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 text-center">
            <p className="text-[10px] uppercase tracking-wider text-charcoal/50 dark:text-cream/50">
              Pending Review
            </p>
            <h5 className="text-lg font-bold text-primary dark:text-cream mt-1">
              {contentAnalytics.contributions_pending}
            </h5>
          </div>
        </div>
      )}

      {/* Filters & Table */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
          <div className="flex gap-2 w-full sm:max-w-md">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search assets by title..."
              className="w-full text-xs sm:text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none focus:border-primary"
            />
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs text-charcoal/50 dark:text-cream/50">Type:</span>
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="text-xs rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-2.5 py-1.5 text-charcoal dark:text-cream focus:outline-none"
            >
              <option value="">All Types</option>
              <option value="tangible">Tangible (Monuments/Sites)</option>
              <option value="intangible">Intangible (Arts/Traditional)</option>
            </select>
          </div>
        </div>

        <StatTable
          title="Monuments & Traditonal Assets Directory"
          data={filteredAssets}
          columns={[
            { header: "Asset Title", accessorKey: "title", className: "font-semibold text-primary" },
            {
              header: "Type",
              accessorKey: (row) => (
                <span className="capitalize px-1.5 py-0.5 bg-secondary/15 text-secondary border border-secondary/25 rounded text-[10px] font-semibold">
                  {row.heritage_type}
                </span>
              ),
            },
            { header: "Category", accessorKey: "category" },
            {
              header: "Status",
              accessorKey: (row) => (
                <span
                  className={`px-2 py-0.5 rounded border uppercase text-[10px] font-bold ${
                    row.status === "published"
                      ? "bg-accent/20 text-accent border-accent/30"
                      : row.status === "draft"
                      ? "bg-secondary/15 text-secondary border-secondary/25"
                      : "bg-primary/20 text-primary border-primary/30"
                  }`}
                >
                  {row.status.replace("_", " ")}
                </span>
              ),
            },
            {
              header: "Created Date",
              accessorKey: (row) => new Date(row.created_at).toLocaleDateString(),
            },
            {
              header: "Actions",
              accessorKey: (row) => (
                <Link
                  href={`/heritage/${row.id}`}
                  className="text-primary hover:underline text-xs font-semibold"
                >
                  View Details
                </Link>
              ),
            },
          ]}
        />
      </div>
    </div>
  );
}
