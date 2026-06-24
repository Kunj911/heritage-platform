"use client";

import React, { useEffect, useState } from "react";
import { useSystemHealthStore } from "@/stores/systemHealth";
import { SystemHealthWidget } from "@/components/admin/SystemHealthWidget";
import { StatTable } from "@/components/admin/StatTable";

export default function SystemHealthPage() {
  const { currentHealth, history, isLoading, fetchCurrentHealth, fetchHealthHistory } =
    useSystemHealthStore();
  const [componentFilter, setComponentFilter] = useState("");

  useEffect(() => {
    fetchCurrentHealth();
    fetchHealthHistory();
  }, []);

  const handleRefreshAll = () => {
    fetchCurrentHealth();
    fetchHealthHistory(componentFilter || undefined);
  };

  const handleFilterChange = (val: string) => {
    setComponentFilter(val);
    fetchHealthHistory(val || undefined);
  };

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          System Diagnostics & Health
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          Live verification of internal dependencies and API endpoint response latency histories.
        </p>
      </div>

      <SystemHealthWidget
        health={currentHealth}
        isLoading={isLoading}
        onRefresh={handleRefreshAll}
      />

      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <h3 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
            Historical Diagnostic Logs
          </h3>

          <div className="flex items-center gap-2">
            <span className="text-xs text-charcoal/50 dark:text-cream/50">Filter component:</span>
            <select
              value={componentFilter}
              onChange={(e) => handleFilterChange(e.target.value)}
              className="text-xs rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-2.5 py-1.5 text-charcoal dark:text-cream focus:outline-none"
            >
              <option value="">All Services</option>
              <option value="api">API Endpoint</option>
              <option value="postgres">PostgreSQL</option>
              <option value="redis">Redis Cache</option>
              <option value="opensearch">OpenSearch</option>
              <option value="storage">R2 Storage</option>
              <option value="notifications">Notification Delivery</option>
            </select>
          </div>
        </div>

        <StatTable
          title="Health Check Log History"
          data={history}
          columns={[
            { header: "Component", accessorKey: "component", className: "uppercase font-semibold text-secondary" },
            {
              header: "Status",
              accessorKey: (row) => (
                <span
                  className={`px-2 py-0.5 rounded border uppercase text-[10px] font-bold ${
                    row.status === "healthy"
                      ? "bg-accent/20 text-accent border-accent/30"
                      : row.status === "degraded"
                      ? "bg-secondary/15 text-secondary border-secondary/25"
                      : "bg-alert/20 text-alert border-alert/30"
                  }`}
                >
                  {row.status}
                </span>
              ),
            },
            {
              header: "Latency",
              accessorKey: (row) =>
                row.response_time_ms !== null ? `${row.response_time_ms} ms` : "N/A",
            },
            {
              header: "Host/Endpoint Check Details",
              accessorKey: (row) => {
                if (row.error_message) {
                  return <span className="text-alert font-mono text-xs">{row.error_message}</span>;
                }
                return (
                  <span className="text-xs text-charcoal/65 dark:text-cream/65 font-mono truncate max-w-xs block">
                    {JSON.stringify(row.details)}
                  </span>
                );
              },
            },
            {
              header: "Timestamp",
              accessorKey: (row) => new Date(row.checked_at).toLocaleString(),
            },
          ]}
        />
      </div>
    </div>
  );
}
