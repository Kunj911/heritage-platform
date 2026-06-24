import { memo, useState, useRef, useEffect, useCallback, useMemo } from "react";
import { useReactFlow } from "@xyflow/react";
import type { PersonDTO } from "../../../../services/family-tree";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { getFullName, getInitials } from "../utils/helpers";
import { COLORS, ZOOM, GEN_LABELS, getRelationshipColor } from "../utils/constants";

interface SearchBarProps {
  persons: PersonDTO[];
  onSelectPerson: (id: string) => void;
}

type SearchField = "name" | "branch" | "generation";

const searchFields: { key: SearchField; label: string }[] = [
  { key: "name", label: "Name" },
  { key: "branch", label: "Branch" },
  { key: "generation", label: "Generation" },
];

function SearchBarInner({ persons, onSelectPerson }: SearchBarProps) {
  const viewerId = useFamilyTreeStore((s) => s.viewerId);
  const relationshipLabelMap = useFamilyTreeStore((s) => s.relationshipLabelMap);
  const [query, setQuery] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [activeFilter, setActiveFilter] = useState<SearchField | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);
  const reactFlow = useReactFlow();

  const filtered = useMemo(() => {
    if (!query) return [];
    const q = query.toLowerCase();

    return persons
      .filter((p) => {
        if (activeFilter === "name") {
          const fullName = getFullName(p).toLowerCase();
          return fullName.includes(q);
        }
        if (activeFilter === "branch") {
          return (p.branch_name || "").toLowerCase().includes(q);
        }
        if (activeFilter === "generation") {
          const genStr = String(p.generation_level ?? "");
          return genStr.includes(q);
        }

        // Default: search across all fields
        return (
          getFullName(p).toLowerCase().includes(q) ||
          (p.last_name || "").toLowerCase().includes(q) ||
          (p.branch_name || "").toLowerCase().includes(q) ||
          String(p.generation_level ?? "").includes(q)
        );
      })
      .slice(0, 16);
  }, [query, persons, activeFilter]);

  const handleSelect = useCallback(
    (id: string) => {
      onSelectPerson(id);
      setQuery("");
      setIsOpen(false);
      const rfNode = reactFlow.getNode(id);
      if (rfNode) {
        reactFlow.setCenter(rfNode.position.x + 70, rfNode.position.y + 26, {
          zoom: ZOOM.CENTER_ZOOM,
          duration: 500,
        });
      }
    },
    [onSelectPerson, reactFlow],
  );

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        setSelectedIndex((prev) => Math.min(prev + 1, filtered.length - 1));
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        setSelectedIndex((prev) => Math.max(prev - 1, 0));
      } else if (e.key === "Enter" && filtered[selectedIndex]) {
        e.preventDefault();
        handleSelect(filtered[selectedIndex].id);
      } else if (e.key === "Escape") {
        setIsOpen(false);
        inputRef.current?.blur();
      }
    },
    [filtered, selectedIndex, handleSelect],
  );

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  useEffect(() => {
    if (listRef.current && selectedIndex >= 0) {
      const item = listRef.current.children[selectedIndex] as HTMLElement;
      item?.scrollIntoView({ block: "nearest" });
    }
  }, [selectedIndex]);

  const showSearchHints = isOpen && filtered.length === 0 && query.length > 0;

  return (
    <div className="relative">
      <div className="flex items-center gap-1">
        <input
          ref={inputRef}
          type="text"
          placeholder={activeFilter ? `Search ${activeFilter}...` : "Search members..."}
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          onKeyDown={handleKeyDown}
          onBlur={() => setTimeout(() => setIsOpen(false), 250)}
          className="bg-slate-800 text-white text-xs px-3 py-1.5 rounded-lg border border-slate-600 w-40 focus:outline-none focus:border-amber-500 transition-colors placeholder-slate-500"
          style={{ backgroundColor: COLORS.BG_PANEL, color: COLORS.TEXT_PRIMARY }}
        />
        <div className="relative">
          <button
            onClick={() => {
              setActiveFilter(activeFilter ? null : "name");
              setQuery("");
            }}
            className={`text-[9px] px-1.5 py-1 rounded ${
              activeFilter ? "bg-amber-500/20 text-amber-400" : "text-slate-500 hover:text-slate-300"
            } transition-colors`}
            title="Toggle field filter"
          >
            {activeFilter ? activeFilter[0].toUpperCase() + activeFilter.slice(1, 3) : "All"}
          </button>
          {activeFilter && (
            <div
              className="absolute top-full right-0 mt-1 z-50 rounded-lg shadow-2xl overflow-hidden w-28"
              style={{
                backgroundColor: COLORS.BG_PANEL,
                border: `1px solid ${COLORS.CARD_BORDER}`,
              }}
            >
              {searchFields.map((field) => (
                <button
                  key={field.key}
                  onMouseDown={(e) => {
                    e.preventDefault();
                    setActiveFilter(field.key === activeFilter ? null : field.key);
                    setQuery("");
                  }}
                  className={`w-full text-left px-2.5 py-1.5 text-[10px] transition-colors ${
                    field.key === activeFilter
                      ? "bg-amber-500/20 text-amber-400"
                      : "text-slate-400 hover:bg-slate-700"
                  }`}
                >
                  {field.label}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Clear button */}
      {query && (
        <button
          onClick={() => {
            setQuery("");
            setIsOpen(false);
          }}
          className="absolute right-10 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white text-xs"
        >
          {"\u2715"}
        </button>
      )}

      {/* Results */}
      {isOpen && filtered.length > 0 && (
        <div
          ref={listRef}
          className="absolute top-full mt-1 right-0 z-50 rounded-lg shadow-2xl overflow-hidden max-h-80 overflow-y-auto w-72"
          style={{
            backgroundColor: COLORS.BG_PANEL,
            border: `1px solid ${COLORS.CARD_BORDER}`,
          }}
        >
          {filtered.map((p, i) => (
            <button
              key={p.id}
              onMouseDown={() => handleSelect(p.id)}
              onMouseEnter={() => setSelectedIndex(i)}
              className="flex items-center gap-2 w-full text-left px-3 py-2 text-xs transition-colors"
              style={{
                backgroundColor: i === selectedIndex ? "rgba(245,158,11,0.15)" : "transparent",
                color: COLORS.TEXT_SECONDARY,
              }}
            >
              <span
                className="w-6 h-6 rounded-full flex items-center justify-center text-[8px] font-bold text-white shrink-0 overflow-hidden"
                style={{
                  backgroundColor: p.gender === "male" ? COLORS.MALE : p.gender === "female" ? COLORS.FEMALE : COLORS.ACCENT,
                }}
              >
                {p.photo_url ? (
                  <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
                ) : getInitials(p)}
              </span>
              <div className="min-w-0 flex-1">
                <span className="text-white text-[11px] block truncate">{getFullName(p)}</span>
                {p.nickname && <span className="text-[8px] italic text-slate-500 block truncate">&ldquo;{p.nickname}&rdquo;</span>}
                <span className="text-[8px] text-slate-500 flex items-center gap-1.5 flex-wrap">
                  {p.id === viewerId && (
                    <span className="text-[8px]" style={{ color: COLORS.HIGHLIGHT }}>You</span>
                  )}
                  {p.id !== viewerId && relationshipLabelMap[p.id] && (
                    <span className="text-[8px]" style={{ color: getRelationshipColor(relationshipLabelMap[p.id]) }}>{relationshipLabelMap[p.id]}</span>
                  )}
                  {p.generation_level !== null && (
                    <span>{GEN_LABELS[p.generation_level] || `G${p.generation_level}`}</span>
                  )}
                  {p.branch_name && <span>&middot; {p.branch_name}</span>}
                </span>
              </div>
              <span className="text-slate-600">&rarr;</span>
            </button>
          ))}
        </div>
      )}

      {/* No results hint */}
      {showSearchHints && (
        <div
          className="absolute top-full mt-1 right-0 z-50 rounded-lg shadow-2xl overflow-hidden w-72 p-4 text-center"
          style={{
            backgroundColor: COLORS.BG_PANEL,
            border: `1px solid ${COLORS.CARD_BORDER}`,
          }}
        >
          <p className="text-[10px] text-slate-500">No members found</p>
          <p className="text-[8px] text-slate-600 mt-1">
            Try searching by name, branch, or generation
          </p>
        </div>
      )}
    </div>
  );
}

export default memo(SearchBarInner);
