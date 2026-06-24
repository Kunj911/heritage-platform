import { memo, useState } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { getFullName, getInitials } from "../utils/helpers";
import { NODE_DIMENSIONS, COLORS, getRelationshipColor } from "../utils/constants";

type HighlightState = "selected" | "ancestor" | "descendant" | "dimmed" | "normal" | "path";

function getBorderStyle(state: HighlightState, selected: boolean) {
  if (selected || state === "selected")
    return { color: COLORS.HIGHLIGHT, width: 3, glow: `0 0 14px ${COLORS.HIGHLIGHT}66` };
  if (state === "ancestor")
    return { color: "#FBBF24", width: 2, glow: "0 0 8px rgba(251,191,36,0.35)" };
  if (state === "descendant")
    return { color: "#34D399", width: 2, glow: "0 0 8px rgba(52,211,153,0.35)" };
  if (state === "path")
    return { color: COLORS.ACCENT, width: 2.5, glow: `0 0 10px ${COLORS.ACCENT}66` };
  return { color: COLORS.CARD_BORDER, width: 1, glow: "none" };
}

function PersonNodeInner({ data, selected }: NodeProps) {
  const persons = useFamilyTreeStore((s) => s.persons);
  const selectedPersonId = useFamilyTreeStore((s) => s.selectedPersonId);
  const labelMap = useFamilyTreeStore((s) => s.relationshipLabelMap);
  const [hovered, setHovered] = useState(false);

  const personId = data.personId as string;
  const p = persons.find((p) => p.id === personId);
  if (!p) return null;

  const highlightState = (data.highlightState as HighlightState) || "normal";
  const isDimmed = highlightState === "dimmed";
  const border = getBorderStyle(highlightState, selected);
  const initials = getInitials(p);
  const isRoot = selectedPersonId === personId;
  const isDirectLineage = (data.isDirectLineage as boolean) || false;

  const relationshipLabel = isRoot ? "You" : (labelMap[personId] || "");
  const relColor = isRoot ? COLORS.RELATION_SELF : getRelationshipColor(relationshipLabel);
  const showRel = relationshipLabel.length > 0;
  const isDeceased = !p.living_status;

  const w = NODE_DIMENSIONS.PERSON_COMPACT.width;
  const h = NODE_DIMENSIONS.PERSON_COMPACT.height;

  return (
    <div className="relative select-none cursor-pointer" style={{ width: w, height: h }}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      <div
        className="relative rounded-lg overflow-hidden transition-all duration-150"
        style={{
          width: w,
          height: h,
          backgroundColor: COLORS.CARD_BG,
          borderColor: isRoot ? COLORS.HIGHLIGHT : border.color,
          borderWidth: isRoot ? 2.5 : border.width,
          borderStyle: "solid",
          cursor: "pointer",
          opacity: isDimmed ? 0.2 : 1,
          boxShadow: isRoot
            ? `0 0 0 2px ${COLORS.HIGHLIGHT}, 0 0 20px rgba(245,158,11,0.25)`
            : hovered ? `0 0 0 2px ${relColor}66, 0 4px 12px rgba(0,0,0,0.3)` : `0 1px 4px rgba(0,0,0,0.2)`,
          transform: hovered ? "scale(1.03)" : "scale(1)",
          transition: "transform 0.15s ease, opacity 0.2s ease, box-shadow 0.15s ease",
          filter: isDimmed ? "grayscale(1)" : "none",
        }}
      >
        {/* Relationship accent bar */}
        <div className="absolute left-0 top-0 bottom-0" style={{
          width: isDirectLineage ? 4 : 3,
          backgroundColor: isDirectLineage ? "#FBBF24" : (showRel ? relColor : COLORS.MALE),
          borderRadius: "6px 0 0 6px",
          boxShadow: isDirectLineage ? "0 0 6px rgba(251,191,36,0.5)" : "none",
        }} />

        {/* "You" badge */}
        {isRoot && (
          <div className="absolute -top-[7px] left-1/2 -translate-x-1/2 px-2 py-[1px] rounded-full text-[7px] font-bold uppercase tracking-wider z-10"
            style={{ backgroundColor: COLORS.HIGHLIGHT, color: "#000" }}>
            You
          </div>
        )}

        {/* Deceased stamp */}
        {isDeceased && (
          <div className="absolute inset-0 pointer-events-none rounded-lg flex items-center justify-center">
            <div className="text-[6px] font-bold uppercase tracking-widest text-slate-500/40 -rotate-12">
              Deceased
            </div>
          </div>
        )}

        {/* Content: Avatar + Name + Relationship */}
        <div className="flex items-center h-full pl-[10px] pr-2 gap-2">
          <div className="w-[28px] h-[28px] rounded-full flex items-center justify-center text-[8px] font-bold text-white shrink-0 overflow-hidden"
            style={{
              backgroundColor: showRel ? relColor : COLORS.MALE,
              outline: `2px solid ${p.living_status ? COLORS.ALIVE : COLORS.DECEASED}`,
              outlineOffset: -1,
            }}>
            {p.photo_url ? (
              <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
            ) : initials}
          </div>

          <div className="min-w-0 flex-1">
            <div className="text-[10px] font-bold truncate leading-tight" style={{ color: COLORS.TEXT_PRIMARY }}>
              {p.first_name.length > 12 ? p.first_name.substring(0, 11) + "\u2026" : p.first_name}
            </div>
            {p.nickname && (
              <div className="text-[8px] italic truncate leading-tight" style={{ color: COLORS.TEXT_MUTED }}>
                &ldquo;{p.nickname}&rdquo;
              </div>
            )}
            {showRel && (
              <div className="text-[9px] font-semibold truncate leading-tight" style={{ color: relColor }}>
                {relationshipLabel.length > 18 ? relationshipLabel.substring(0, 17) + "\u2026" : relationshipLabel}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Hover tooltip */}
      {hovered && (
        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 px-2.5 py-1 rounded text-[9px] whitespace-nowrap pointer-events-none z-50"
          style={{ backgroundColor: COLORS.BG_PANEL, color: COLORS.TEXT_PRIMARY, border: `1px solid ${COLORS.CARD_BORDER}`, boxShadow: "0 4px 12px rgba(0,0,0,0.4)" }}>
          {getFullName(p)}
          {showRel && <span className="ml-1.5" style={{ color: relColor }}>({relationshipLabel})</span>}
        </div>
      )}

      <Handle type="target" position={Position.Top} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="source" position={Position.Bottom} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="target" position={Position.Left} style={{ opacity: 0, width: 0, height: 0 }} />
      <Handle type="source" position={Position.Right} style={{ opacity: 0, width: 0, height: 0 }} />
    </div>
  );
}

export default memo(PersonNodeInner);
