"use client";

import React from "react";
import { cn } from "../../lib/utils";

interface Column<T> {
  header: string;
  accessorKey: keyof T | ((row: T) => React.ReactNode);
  className?: string;
}

interface StatTableProps<T> {
  title: string;
  data: T[];
  columns: Column<T>[];
  onRowClick?: (row: T) => void;
  emptyMessage?: string;
  className?: string;
}

export function StatTable<T extends { id: string | number }>({
  title,
  data,
  columns,
  onRowClick,
  emptyMessage = "No records found",
  className,
}: StatTableProps<T>) {
  return (
    <div
      className={cn(
        "rounded-lg border border-charcoal/10 dark:border-cream/10 overflow-hidden shadow-sm glass-panel bg-white/5",
        className
      )}
    >
      <div className="px-5 py-4 border-b border-charcoal/10 dark:border-cream/10 bg-white/5">
        <h4 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
          {title}
        </h4>
      </div>

      <div className="overflow-x-auto w-full">
        {data.length === 0 ? (
          <div className="px-5 py-12 text-center text-xs sm:text-sm text-charcoal/50 dark:text-cream/50 font-medium">
            {emptyMessage}
          </div>
        ) : (
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-charcoal/10 dark:border-cream/10 bg-charcoal/5 dark:bg-cream/5">
                {columns.map((col, idx) => (
                  <th
                    key={idx}
                    className={cn(
                      "px-5 py-3 text-xs uppercase font-display font-semibold tracking-wider text-charcoal/65 dark:text-cream/65",
                      col.className
                    )}
                  >
                    {col.header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.map((row) => (
                <tr
                  key={row.id}
                  onClick={() => onRowClick?.(row)}
                  className={cn(
                    "border-b border-charcoal/5 dark:border-cream/5 hover:bg-charcoal/5 dark:hover:bg-cream/5 transition-colors duration-150",
                    onRowClick && "cursor-pointer"
                  )}
                >
                  {columns.map((col, idx) => (
                    <td
                      key={idx}
                      className={cn(
                        "px-5 py-3.5 text-xs sm:text-sm text-charcoal/80 dark:text-cream/80 font-sans",
                        col.className
                      )}
                    >
                      {typeof col.accessorKey === "function"
                        ? col.accessorKey(row)
                        : (row[col.accessorKey] as React.ReactNode)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
