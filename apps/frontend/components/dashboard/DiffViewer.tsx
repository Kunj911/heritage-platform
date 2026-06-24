// apps/frontend/components/dashboard/DiffViewer.tsx

import React from "react";

interface DiffViewerProps {
  current?: Record<string, any>;
  proposed: Record<string, any>;
}

export const DiffViewer: React.FC<DiffViewerProps> = ({ current = {}, proposed }) => {
  // Extract fields to compare
  const fieldsToCompare = [
    { key: "title", label: "Title" },
    { key: "summary", label: "Summary" },
    { key: "description", label: "Description", isTextArea: true },
    { key: "heritage_type", label: "Heritage Type" },
    { key: "latitude", label: "Latitude" },
    { key: "longitude", label: "Longitude" },
    { key: "address", label: "Location Address" }
  ];

  // Helper to resolve nested location fields if they exist
  const getValue = (obj: any, key: string) => {
    if (!obj) return "";
    if (key === "latitude" || key === "longitude" || key === "address") {
      if (obj.location) {
        return obj.location[key] !== undefined ? String(obj.location[key]) : "";
      }
      return obj[key] !== undefined ? String(obj[key]) : "";
    }
    return obj[key] !== undefined ? String(obj[key]) : "";
  };

  const hasChanges = fieldsToCompare.some(field => {
    const orig = getValue(current, field.key).trim();
    const prop = getValue(proposed, field.key).trim();
    return orig !== prop;
  });

  if (!hasChanges) {
    return (
      <div className="p-6 text-center border rounded-lg bg-cream/35 dark:bg-charcoal/35 border-charcoal/10 dark:border-cream/10">
        <span className="text-sm text-charcoal/60 dark:text-cream/60">No differences detected between versions.</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-semibold text-charcoal/50 dark:text-cream/50 uppercase tracking-wider">
        <div>Current Published Version</div>
        <div>Proposed Contribution Version</div>
      </div>

      <div className="space-y-6">
        {fieldsToCompare.map(field => {
          const orig = getValue(current, field.key).trim();
          const prop = getValue(proposed, field.key).trim();
          const isChanged = orig !== prop;

          if (!isChanged) return null; // Only show changed fields

          const isAddition = orig === "" && prop !== "";
          const isDeletion = orig !== "" && prop === "";
          const isModification = orig !== "" && prop !== "" && orig !== prop;

          return (
            <div key={field.key} className="border rounded-lg overflow-hidden border-charcoal/10 dark:border-cream/10 bg-cream dark:bg-charcoal">
              <div className="px-4 py-2 bg-charcoal/5 dark:bg-cream/5 border-b border-charcoal/5 dark:border-cream/5 flex justify-between items-center">
                <span className="text-xs font-bold text-primary dark:text-cream">{field.label}</span>
                <span className={`px-2 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider ${
                  isAddition 
                    ? "bg-accent/15 text-accent border border-accent/20" 
                    : isDeletion 
                    ? "bg-alert/15 text-alert border border-alert/20" 
                    : "bg-secondary/15 text-secondary border border-secondary/20"
                }`}>
                  {isAddition ? "Added" : isDeletion ? "Removed" : "Modified"}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-charcoal/10 dark:divide-cream/10">
                {/* Left: Original */}
                <div className={`p-4 text-sm font-sans ${orig ? "bg-alert/5 text-charcoal dark:text-cream" : "bg-charcoal/5 text-charcoal/40 dark:text-cream/40 italic"}`}>
                  {orig ? (
                    field.isTextArea ? (
                      <p className="whitespace-pre-line leading-relaxed">{orig}</p>
                    ) : (
                      <span>{orig}</span>
                    )
                  ) : (
                    <span>[Not specified]</span>
                  )}
                </div>

                {/* Right: Proposed */}
                <div className={`p-4 text-sm font-sans ${prop ? "bg-accent/5 text-charcoal dark:text-cream" : "bg-charcoal/5 text-charcoal/40 dark:text-cream/40 italic"}`}>
                  {prop ? (
                    field.isTextArea ? (
                      <p className="whitespace-pre-line leading-relaxed">{prop}</p>
                    ) : (
                      <span>{prop}</span>
                    )
                  ) : (
                    <span>[Removed]</span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default DiffViewer;
