"use client";

import React, { useEffect, useState } from "react";
import { useAdminStore } from "@/stores/admin";
import { StatTable } from "@/components/admin/StatTable";

export default function UserManagementPage() {
  const { users, usersCount, isLoading, fetchUsers } = useAdminStore();
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(0);
  const limit = 10;

  useEffect(() => {
    fetchUsers(limit, page * limit, search || undefined);
  }, [page, search]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(0);
    fetchUsers(limit, 0, search || undefined);
  };

  const totalPages = Math.ceil(usersCount / limit);

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          User Account Directory
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          Search and verify registered user profiles, status, and role permission assignments.
        </p>
      </div>

      <div className="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
        <form onSubmit={handleSearchSubmit} className="flex gap-2 w-full sm:max-w-md">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search accounts by email or name..."
            className="w-full text-xs sm:text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none focus:border-primary"
          />
          <button
            type="submit"
            className="px-4 py-2 bg-primary text-cream hover:bg-primary/95 rounded text-xs sm:text-sm font-semibold transition-colors"
          >
            Search
          </button>
        </form>

        <span className="text-xs font-semibold text-charcoal/60 dark:text-cream/60 bg-charcoal/5 dark:bg-cream/5 px-3 py-1.5 rounded border border-charcoal/10 dark:border-cream/10">
          Total Users: <strong className="text-secondary">{usersCount}</strong>
        </span>
      </div>

      <div className="space-y-4">
        <StatTable
          title="Registered Users Directory"
          data={users}
          columns={[
            { header: "Display Name", accessorKey: "display_name", className: "font-semibold text-primary" },
            { header: "Email Address", accessorKey: "email" },
            {
              header: "Status",
              accessorKey: (row) => (
                <span
                  className={`px-2 py-0.5 rounded border uppercase text-[10px] font-bold ${
                    row.status === "active"
                      ? "bg-accent/20 text-accent border-accent/30"
                      : "bg-alert/20 text-alert border-alert/30"
                  }`}
                >
                  {row.status}
                </span>
              ),
            },
            {
              header: "Assigned Roles",
              accessorKey: (row) => (
                <div className="flex flex-wrap gap-1">
                  {row.roles.map((role) => (
                    <span
                      key={role}
                      className="px-1.5 py-0.5 bg-secondary/15 text-secondary border border-secondary/25 rounded text-[10px] font-semibold"
                    >
                      {role}
                    </span>
                  ))}
                </div>
              ),
            },
            {
              header: "Joined Date",
              accessorKey: (row) =>
                row.created_at ? new Date(row.created_at).toLocaleDateString() : "—",
            },
          ]}
        />

        {/* Pagination controls */}
        {totalPages > 1 && (
          <div className="flex justify-between items-center pt-2">
            <button
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              disabled={page === 0}
              className="px-3 py-1.5 border border-charcoal/20 dark:border-cream/20 text-xs font-semibold rounded hover:bg-charcoal/5 dark:hover:bg-cream/5 disabled:opacity-40 transition-colors"
            >
              Previous Page
            </button>
            <span className="text-xs text-charcoal/60 dark:text-cream/60">
              Page {page + 1} of {totalPages}
            </span>
            <button
              onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              disabled={page === totalPages - 1}
              className="px-3 py-1.5 border border-charcoal/20 dark:border-cream/20 text-xs font-semibold rounded hover:bg-charcoal/5 dark:hover:bg-cream/5 disabled:opacity-40 transition-colors"
            >
              Next Page
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
