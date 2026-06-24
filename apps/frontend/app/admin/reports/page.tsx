"use client";

import React, { useEffect, useState } from "react";
import { useAdminStore } from "@/stores/admin";
import { StatTable } from "@/components/admin/StatTable";
import { adminService } from "@/services/admin";

export default function ReportsPage() {
  const {
    reports,
    reportsCount,
    exports,
    isLoading,
    fetchReports,
    createReport,
    triggerReportExport,
  } = useAdminStore();

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [reportType, setReportType] = useState("publication");
  const [preset, setPreset] = useState("last_30d");
  const [isPublic, setIsPublic] = useState(false);
  const [exportFormat, setExportFormat] = useState<"csv" | "xlsx" | "pdf">("csv");
  
  // Track triggered exports locally for display
  const [localExports, setLocalExports] = useState<any[]>([]);

  useEffect(() => {
    fetchReports();
  }, []);

  const handleCreateReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;

    await createReport({
      name,
      description,
      report_type: reportType,
      date_range_preset: preset,
      is_public: isPublic,
    });

    // Reset fields
    setName("");
    setDescription("");
  };

  const handleTriggerExport = async (reportTypeVal: string) => {
    const exp = await triggerReportExport({
      report_type: reportTypeVal,
      format: exportFormat,
      date_range_preset: "last_30d",
    });

    if (exp) {
      setLocalExports((prev) => [exp, ...prev]);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl sm:text-3xl font-bold font-display text-primary dark:text-cream">
          Saved & Scheduled Reports
        </h1>
        <p className="text-xs sm:text-sm text-charcoal/60 dark:text-cream/60">
          Configure saved data filters, schedule reports generation, and trigger CSV/Excel exports.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left column: Create Form */}
        <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4 h-fit">
          <h3 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
            Configure Saved Report
          </h3>
          <form onSubmit={handleCreateReport} className="space-y-4">
            <div className="space-y-1">
              <label className="text-[11px] font-bold text-charcoal/60 dark:text-cream/60 uppercase">
                Report Title
              </label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Monthly Publication Review"
                className="w-full text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none focus:border-primary"
              />
            </div>

            <div className="space-y-1">
              <label className="text-[11px] font-bold text-charcoal/60 dark:text-cream/60 uppercase">
                Description
              </label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Provide a short description..."
                className="w-full text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none focus:border-primary h-20"
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-charcoal/60 dark:text-cream/60 uppercase">
                  Data Stream
                </label>
                <select
                  value={reportType}
                  onChange={(e) => setReportType(e.target.value)}
                  className="w-full text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none"
                >
                  <option value="publication">Publications</option>
                  <option value="user_activity">User Logs</option>
                  <option value="moderation">Moderation Queue</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[11px] font-bold text-charcoal/60 dark:text-cream/60 uppercase">
                  Date Range
                </label>
                <select
                  value={preset}
                  onChange={(e) => setPreset(e.target.value)}
                  className="w-full text-sm rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-3 py-2 text-charcoal dark:text-cream focus:outline-none"
                >
                  <option value="last_7d">Last 7 Days</option>
                  <option value="last_30d">Last 30 Days</option>
                  <option value="last_90d">Last 90 Days</option>
                </select>
              </div>
            </div>

            <div className="flex items-center gap-2 pt-2">
              <input
                type="checkbox"
                id="isPublic"
                checked={isPublic}
                onChange={(e) => setIsPublic(e.target.checked)}
                className="rounded text-primary border-charcoal/20"
              />
              <label htmlFor="isPublic" className="text-xs text-charcoal/75 dark:text-cream/75">
                Share this report template with other administrators
              </label>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-2 bg-primary text-cream hover:bg-primary/95 rounded-md font-semibold text-sm transition-colors shadow-sm"
            >
              Save Report Template
            </button>
          </form>
        </div>

        {/* Right columns: List Templates & Exports */}
        <div className="lg:col-span-2 space-y-6">
          <div className="rounded-lg border border-charcoal/10 dark:border-cream/10 p-5 glass-panel bg-white/5 space-y-4">
            <div className="flex justify-between items-center pb-2 border-b border-charcoal/10 dark:border-cream/10">
              <h3 className="text-sm font-semibold font-display uppercase tracking-wider text-charcoal/85 dark:text-cream/85">
                Active Templates ({reportsCount})
              </h3>
              <div className="flex items-center gap-2">
                <span className="text-xs text-charcoal/60 dark:text-cream/60">Export Format:</span>
                <select
                  value={exportFormat}
                  onChange={(e) => setExportFormat(e.target.value as any)}
                  className="text-xs rounded border border-charcoal/20 dark:border-cream/20 bg-charcoal/5 dark:bg-cream/5 px-2 py-1 text-charcoal dark:text-cream focus:outline-none"
                >
                  <option value="csv">CSV (Flat)</option>
                  <option value="xlsx">XLSX (Spreadsheet)</option>
                  <option value="pdf">PDF (Document)</option>
                </select>
              </div>
            </div>

            {reports.length === 0 ? (
              <p className="text-xs text-charcoal/40 dark:text-cream/40 py-4 text-center">
                No templates configured. Save a configuration on the left.
              </p>
            ) : (
              <div className="space-y-4.5">
                {reports.map((report) => (
                  <div
                    key={report.id}
                    className="p-4 rounded border border-charcoal/5 dark:border-cream/5 bg-charcoal/5 dark:bg-cream/5 flex justify-between items-start gap-4 hover:border-charcoal/15 transition-all"
                  >
                    <div className="space-y-1">
                      <h4 className="text-sm font-bold text-primary dark:text-cream">
                        {report.name}
                      </h4>
                      {report.description && (
                        <p className="text-xs text-charcoal/60 dark:text-cream/60">
                          {report.description}
                        </p>
                      )}
                      <div className="flex gap-2 pt-1">
                        <span className="text-[10px] bg-secondary/15 text-secondary border border-secondary/25 px-1.5 py-0.5 rounded font-bold uppercase">
                          {report.report_type}
                        </span>
                        <span className="text-[10px] bg-charcoal/10 text-charcoal/70 dark:bg-cream/10 dark:text-cream/70 px-1.5 py-0.5 rounded uppercase">
                          {report.date_range_preset?.replace("_", " ")}
                        </span>
                      </div>
                    </div>

                    <button
                      onClick={() => handleTriggerExport(report.report_type)}
                      className="px-3 py-1.5 bg-secondary hover:bg-secondary/90 text-cream text-xs font-semibold rounded shadow transition-colors flex items-center gap-1.5"
                    >
                      <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                      </svg>
                      Export
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Triggered Exports Jobs Section */}
          {localExports.length > 0 && (
            <StatTable
              title="Recent Export Jobs & Downloads"
              data={localExports}
              columns={[
                { header: "Job ID", accessorKey: "id", className: "font-mono text-xs" },
                { header: "Type", accessorKey: (row) => row.parameters?.report_type || "publication", className: "uppercase font-semibold text-secondary" },
                { header: "Format", accessorKey: "format", className: "uppercase" },
                {
                  header: "Status",
                  accessorKey: (row) => {
                    const localStatus = exports[row.id]?.status || row.status;
                    return (
                      <span
                        className={`px-2 py-0.5 rounded border uppercase text-[10px] font-bold ${
                          localStatus === "completed"
                            ? "bg-accent/20 text-accent border-accent/30"
                            : localStatus === "failed"
                            ? "bg-alert/20 text-alert border-alert/30"
                            : "bg-secondary/15 text-secondary border-secondary/25"
                        }`}
                      >
                        {localStatus}
                      </span>
                    );
                  },
                },
                {
                  header: "Action",
                  accessorKey: (row) => {
                    const localStatus = exports[row.id]?.status || row.status;
                    if (localStatus === "completed") {
                      return (
                        <a
                          href={adminService.getDownloadUrl(row.id)}
                          download
                          className="text-primary hover:underline text-xs font-semibold flex items-center gap-1"
                        >
                          Download File
                        </a>
                      );
                    }
                    return <span className="text-charcoal/40 dark:text-cream/40">—</span>;
                  },
                },
              ]}
            />
          )}
        </div>
      </div>
    </div>
  );
}
