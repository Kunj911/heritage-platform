"use client";

import React, { useEffect } from "react";
import { useAdminStore } from "@/stores/admin";
import { useSystemHealthStore } from "@/stores/systemHealth";
import { MetricCard } from "@/components/admin/MetricCard";
import { SystemHealthWidget } from "@/components/admin/SystemHealthWidget";
import Link from "next/link";

export default function AdminDashboardPage() {
  const { dashboardSummary, isLoading, fetchDashboardSummary } = useAdminStore();
  const { currentHealth, isLoading: isHealthLoading, fetchCurrentHealth } = useSystemHealthStore();

  useEffect(() => {
    fetchDashboardSummary();
    fetchCurrentHealth();
  }, []);

  const handleRefreshHealth = () => {
    fetchCurrentHealth();
    fetchDashboardSummary();
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Welcome & Overview header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
            Executive Overview
          </h1>
          <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
            Real-time platform metrics, user engagement, and services diagnostic logs.
          </p>
        </div>
        <button
          onClick={handleRefreshHealth}
          disabled={isLoading || isHealthLoading}
          className="px-4 py-2 bg-secondary text-cream hover:bg-secondary/95 rounded-md text-xs sm:text-sm font-semibold shadow-sm transition-colors duration-150 flex items-center gap-2"
        >
          <svg
            className={`h-4 w-4 ${isLoading || isHealthLoading ? "animate-spin" : ""}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 1121.21 7.89M9 11l3 3L22 4"
            />
          </svg>
          Refresh Metrics
        </button>
      </div>

      {/* Primary Counters Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        <MetricCard
          title="Total Users"
          value={dashboardSummary?.total_users ?? "—"}
          change={{ value: 12.4, type: "increase" }}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
              />
            </svg>
          }
        />
        <MetricCard
          title="Daily Active Users"
          value={dashboardSummary?.active_users_today ?? "—"}
          change={{ value: 4.8, type: "increase" }}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M13 10V3L4 14h7v7l9-11h-7z"
              />
            </svg>
          }
        />
        <MetricCard
          title="Heritage Assets"
          value={dashboardSummary?.total_heritage_assets ?? "—"}
          change={{ value: 8.2, type: "increase" }}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"
              />
            </svg>
          }
        />
        <MetricCard
          title="Pending Moderation"
          value={dashboardSummary?.pending_reviews ?? "—"}
          change={{ value: 20.5, type: "decrease" }}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
              />
            </svg>
          }
        />
        <MetricCard
          title="Search Queries (Today)"
          value={dashboardSummary?.search_queries_today ?? "—"}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
          }
        />
        <MetricCard
          title="Map Views (Today)"
          value={dashboardSummary?.map_views_today ?? "—"}
          icon={
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"
              />
            </svg>
          }
        />
      </div>

      {/* Live System Diagnostics */}
      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <h2 className="text-lg font-bold font-display text-primary dark:text-cream uppercase tracking-wide">
            Live Dependency Diagnostics
          </h2>
          <Link
            href="/admin/system-health"
            className="text-xs font-semibold text-secondary hover:text-primary dark:hover:text-cream underline uppercase tracking-wider"
          >
            Detailed Logs & History
          </Link>
        </div>
        <SystemHealthWidget
          health={currentHealth}
          isLoading={isHealthLoading}
          onRefresh={handleRefreshHealth}
        />
      </div>
    </div>
  );
}
