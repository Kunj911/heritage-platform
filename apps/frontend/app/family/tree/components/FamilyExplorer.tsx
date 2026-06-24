import { memo, useState, useEffect } from "react";
import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { getFullName, getLifespan, getInitials } from "../utils/helpers";
import { COLORS } from "../utils/constants";

interface FamilyExplorerProps {
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
  familyId: string;
  onSelectPerson: (id: string) => void;
  onClose: () => void;
}

interface RelationGroup {
  label: string;
  persons: Array<{ id: string; name: string; initials: string; gender: string; relationshipLabel?: string }>;
}

function FamilyExplorerInner({
  persons,
  relationships,
  marriages,
  familyId,
  onSelectPerson,
  onClose,
}: FamilyExplorerProps) {
  const selectedPersonId = useFamilyTreeStore((s) => s.selectedPersonId);
  const viewerId = useFamilyTreeStore((s) => s.viewerId);
  const relationshipLabelMap = useFamilyTreeStore((s) => s.relationshipLabelMap);
  const relationshipPath = useFamilyTreeStore((s) => s.relationshipPath);
  const fetchRelationshipPath = useFamilyTreeStore((s) => s.fetchRelationshipPath);
  const relationshipDrawer = useFamilyTreeStore((s) => s.relationshipDrawer);
  const fetchRelationshipDrawer = useFamilyTreeStore((s) => s.fetchRelationshipDrawer);
  const [activeTab, setActiveTab] = useState<"details" | "relations" | "timeline">("details");

  const selectedPerson = selectedPersonId
    ? persons.find((p) => p.id === selectedPersonId)
    : null;

  // Fetch relationship path and drawer from viewer to selected person
  useEffect(() => {
    if (viewerId && selectedPersonId && viewerId !== selectedPersonId) {
      fetchRelationshipPath(familyId, selectedPersonId);
      fetchRelationshipDrawer(familyId, selectedPersonId);
    }
  }, [viewerId, selectedPersonId, familyId, fetchRelationshipPath, fetchRelationshipDrawer]);

  if (!selectedPerson) {
    return (
      <div
        className="w-72 shrink-0 overflow-y-auto p-6 text-center"
        style={{ backgroundColor: COLORS.BG_PANEL, borderLeft: `1px solid ${COLORS.CARD_BORDER}` }}
      >
        <p className="text-xs text-slate-500 mt-4">Select a person to view details</p>
      </div>
    );
  }

  // Build relation groups
  const groups: RelationGroup[] = [];
  const seenIds = new Set<string>();

  // Spouse(s)
  const spouses = marriages
    .filter((m) => m.spouse_1_id === selectedPerson.id || m.spouse_2_id === selectedPerson.id)
    .map((m) => {
      const spouseId = m.spouse_1_id === selectedPerson.id ? m.spouse_2_id : m.spouse_1_id;
      return persons.find((p) => p.id === spouseId);
    })
    .filter((p): p is PersonDTO => p !== undefined);

  if (spouses.length > 0) {
    groups.push({
      label: spouses.length > 1 ? "Spouses" : "Spouse",
      persons: spouses.map((s) => {
        seenIds.add(s.id);
        return {
          id: s.id,
          name: getFullName(s),
          initials: getInitials(s),
          gender: s.gender,
          relationshipLabel: relationshipLabelMap[s.id],
        };
      }),
    });
  }

  // Parents
  const parents = relationships
    .filter((r) => r.child_id === selectedPerson.id)
    .map((r) => persons.find((p) => p.id === r.parent_id))
    .filter((p): p is PersonDTO => p !== undefined);

  if (parents.length > 0) {
    groups.push({
      label: "Parents",
      persons: parents.map((p) => {
        seenIds.add(p.id);
        return {
          id: p.id,
          name: getFullName(p),
          initials: getInitials(p),
          gender: p.gender,
          relationshipLabel: relationshipLabelMap[p.id],
        };
      }),
    });
  }

  // Children
  const children = relationships
    .filter((r) => r.parent_id === selectedPerson.id)
    .map((r) => persons.find((p) => p.id === r.child_id))
    .filter((p): p is PersonDTO => p !== undefined);

  if (children.length > 0) {
    groups.push({
      label: "Children",
      persons: children.map((c) => {
        seenIds.add(c.id);
        return {
          id: c.id,
          name: getFullName(c),
          initials: getInitials(c),
          gender: c.gender,
          relationshipLabel: relationshipLabelMap[c.id],
        };
      }),
    });
  }

  // Siblings
  const parentIds = relationships
    .filter((r) => r.child_id === selectedPerson.id)
    .map((r) => r.parent_id);

  const siblings = relationships
    .filter((r) => parentIds.includes(r.parent_id) && r.child_id !== selectedPerson.id)
    .map((r) => persons.find((p) => p.id === r.child_id))
    .filter((p): p is PersonDTO => p !== undefined)
    .filter((p, i, arr) => arr.findIndex((x) => x.id === p.id) === i)
    .filter((p) => !seenIds.has(p.id));

  if (siblings.length > 0) {
    groups.push({
      label: "Siblings",
      persons: siblings.map((s) => ({
        id: s.id,
        name: getFullName(s),
        initials: getInitials(s),
        gender: s.gender,
        relationshipLabel: relationshipLabelMap[s.id],
      })),
    });
  }

  const gColor = selectedPerson.gender === "male" ? COLORS.MALE : selectedPerson.gender === "female" ? COLORS.FEMALE : COLORS.ACCENT;

  return (
    <div
      className="w-72 shrink-0 overflow-y-auto"
      style={{ backgroundColor: COLORS.BG_PANEL, borderLeft: `1px solid ${COLORS.CARD_BORDER}` }}
    >
      {/* Header */}
      <div className="p-4 border-b border-slate-700">
        <button
          onClick={onClose}
          className="text-[10px] text-slate-400 hover:text-white mb-3 transition-colors"
        >
          &larr; Close
        </button>

        <div className="flex items-center gap-3">
          <div
            className="w-11 h-11 rounded-full flex items-center justify-center text-sm font-bold text-white shrink-0 overflow-hidden"
            style={{ backgroundColor: gColor }}
          >
            {selectedPerson.photo_url ? (
              <img src={selectedPerson.photo_url} alt="" className="w-full h-full object-cover" />
            ) : getInitials(selectedPerson)}
          </div>
          <div className="min-w-0">
            <h2 className="text-sm font-bold text-white truncate">
              {getFullName(selectedPerson)}
            </h2>
            {selectedPerson.nickname && (
              <p className="text-[10px] italic text-slate-500">&ldquo;{selectedPerson.nickname}&rdquo;</p>
            )}
            <p className="text-[10px] text-slate-400">
              {getLifespan(selectedPerson)}
            </p>
          </div>
        </div>

        {/* Relationship path from viewer to this person */}
        {relationshipPath && viewerId && selectedPersonId && viewerId !== selectedPersonId && (
          <div className="mt-3 mb-2 pt-2 border-t border-slate-700/50">
            <div className="flex items-center flex-wrap gap-1 text-[10px]">
              <span className="flex items-center gap-1">
                <button
                  onClick={() => onSelectPerson(viewerId)}
                  className="text-amber-400 hover:text-amber-300 transition-colors truncate max-w-[80px]"
                  title="You"
                >
                  You
                </button>
              </span>
              {relationshipPath.path.map((step, idx) => (
                <span key={step.person_id} className="flex items-center gap-1">
                  <span className="text-slate-600 text-[8px] mx-0.5">&rarr;</span>
                  <button
                    onClick={() => onSelectPerson(step.person_id)}
                    className={`hover:text-amber-400 transition-colors truncate max-w-[80px] ${
                      step.person_id === selectedPersonId
                        ? "text-amber-300 font-semibold"
                        : "text-slate-400"
                    }`}
                    title={step.full_name}
                  >
                    {step.full_name.split(" ")[0]}
                  </button>
                  {step.relationship_to_viewer && (
                    <span className="text-[8px] px-1 py-0.5 rounded bg-amber-500/10 text-amber-400">
                      {step.relationship_to_viewer}
                    </span>
                  )}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Quick info chips */}
        <div className="flex flex-wrap gap-1.5 mt-3">
          <span
            className="text-[9px] px-2 py-0.5 rounded-full"
            style={{ backgroundColor: `${gColor}22`, color: gColor }}
          >
            {selectedPerson.gender}
          </span>
          {selectedPerson.generation_level !== null && (
            <span
              className="text-[9px] px-2 py-0.5 rounded-full"
              style={{ backgroundColor: "rgba(139,92,246,0.2)", color: COLORS.ACCENT }}
            >
              G{selectedPerson.generation_level}
            </span>
          )}
          <span
            className="text-[9px] px-2 py-0.5 rounded-full"
            style={{
              backgroundColor: selectedPerson.living_status
                ? "rgba(34,197,94,0.2)"
                : "rgba(100,116,139,0.2)",
              color: selectedPerson.living_status ? COLORS.ALIVE : COLORS.DECEASED,
            }}
          >
            {selectedPerson.living_status ? "Living" : "Deceased"}
          </span>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-700">
        <button
          onClick={() => setActiveTab("details")}
          className={`flex-1 text-[10px] py-2 font-medium transition-colors ${
            activeTab === "details"
              ? "text-amber-400 border-b-2 border-amber-400"
              : "text-slate-500 hover:text-slate-300"
          }`}
        >
          Details
        </button>
        <button
          onClick={() => setActiveTab("relations")}
          className={`flex-1 text-[10px] py-2 font-medium transition-colors ${
            activeTab === "relations"
              ? "text-amber-400 border-b-2 border-amber-400"
              : "text-slate-500 hover:text-slate-300"
          }`}
        >
          Relations
        </button>
        <button
          onClick={() => setActiveTab("timeline")}
          className={`flex-1 text-[10px] py-2 font-medium transition-colors ${
            activeTab === "timeline"
              ? "text-amber-400 border-b-2 border-amber-400"
              : "text-slate-500 hover:text-slate-300"
          }`}
        >
          Timeline
        </button>
      </div>

      {/* Tab content */}
      <div className="p-4">
        {activeTab === "details" && (
          <div className="space-y-2 text-xs text-slate-300">
            {selectedPerson.biography && (
              <div className="mb-3">
                <p className="text-[11px] text-slate-400 leading-relaxed italic border-l-2 border-slate-600 pl-2">
                  {selectedPerson.biography}
                </p>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-slate-500">Name</span>
              <span className="text-right text-[11px]">{getFullName(selectedPerson)}</span>
            </div>
            {selectedPerson.middle_name && (
              <div className="flex justify-between">
                <span className="text-slate-500">Middle Name</span>
                <span>{selectedPerson.middle_name}</span>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-slate-500">Gender</span>
              <span className="capitalize">{selectedPerson.gender}</span>
            </div>
            {selectedPerson.generation_level !== null && (
              <div className="flex justify-between">
                <span className="text-slate-500">Generation</span>
                <span>{selectedPerson.generation_level}</span>
              </div>
            )}
            {selectedPerson.branch_name && (
              <div className="flex justify-between">
                <span className="text-slate-500">Branch</span>
                <span>{selectedPerson.branch_name}</span>
              </div>
            )}
            {selectedPerson.birth_place && (
              <div className="flex justify-between">
                <span className="text-slate-500">Born In</span>
                <span>{selectedPerson.birth_place}</span>
              </div>
            )}
            {selectedPerson.native_village && (
              <div className="flex justify-between">
                <span className="text-slate-500">Native Village</span>
                <span>{selectedPerson.native_village}</span>
              </div>
            )}
            {selectedPerson.date_of_birth && (
              <div className="flex justify-between">
                <span className="text-slate-500">Born</span>
                <span>{new Date(selectedPerson.date_of_birth).toLocaleDateString()}</span>
              </div>
            )}
            {selectedPerson.date_of_death && (
              <div className="flex justify-between">
                <span className="text-slate-500">Died</span>
                <span>{new Date(selectedPerson.date_of_death).toLocaleDateString()}</span>
              </div>
            )}
            {selectedPerson.death_place && (
              <div className="flex justify-between">
                <span className="text-slate-500">Died In</span>
                <span>{selectedPerson.death_place}</span>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-slate-500">Status</span>
              <span>{selectedPerson.living_status ? "Living" : "Deceased"}</span>
            </div>
          </div>
        )}

        {activeTab === "timeline" && (
          <div className="space-y-2">
            {(() => {
              const events: Array<{ date: string; type: string; label: string; color: string }> = [];
              if (selectedPerson.birth_year) {
                events.push({ date: String(selectedPerson.birth_year), type: "birth", label: "Born", color: "#22C55E" });
              } else if (selectedPerson.date_of_birth) {
                events.push({ date: new Date(selectedPerson.date_of_birth).toLocaleDateString(), type: "birth", label: "Born", color: "#22C55E" });
              }
              if (selectedPerson.death_year) {
                events.push({ date: String(selectedPerson.death_year), type: "death", label: "Deceased", color: "#64748B" });
              } else if (selectedPerson.date_of_death) {
                events.push({ date: new Date(selectedPerson.date_of_death).toLocaleDateString(), type: "death", label: "Deceased", color: "#64748B" });
              }
              marriages
                .filter((m) => m.spouse_1_id === selectedPerson.id || m.spouse_2_id === selectedPerson.id)
                .forEach((m) => {
                  const sid = m.spouse_1_id === selectedPerson.id ? m.spouse_2_id : m.spouse_1_id;
                  const spouse = persons.find((p) => p.id === sid);
                  if (m.marriage_date) {
                    events.push({ date: new Date(m.marriage_date).toLocaleDateString(), type: "marriage", label: `Married ${spouse ? getFullName(spouse) : ""}`, color: "#EC4899" });
                  } else {
                    events.push({ date: "", type: "marriage", label: `Married to ${spouse ? getFullName(spouse) : "Unknown"}`, color: "#EC4899" });
                  }
                });
              children
                .filter((c) => c.birth_year || c.date_of_birth)
                .forEach((c) => {
                  const date = c.birth_year ? String(c.birth_year) : c.date_of_birth ? new Date(c.date_of_birth).toLocaleDateString() : "";
                  events.push({ date, type: "child", label: `${getFullName(c)} born`, color: "#3B82F6" });
                });
              events.sort((a, b) => {
                const aNum = parseInt(a.date, 10);
                const bNum = parseInt(b.date, 10);
                if (!isNaN(aNum) && !isNaN(bNum)) return aNum - bNum;
                return a.date.localeCompare(b.date);
              });
              if (events.length === 0) {
                return <div className="text-[10px] text-slate-500 text-center py-4">No timeline events available</div>;
              }
              return (
                <div className="relative pl-5">
                  <div className="absolute left-2 top-1 bottom-1 w-px bg-slate-700" />
                  {events.map((ev, i) => (
                    <div key={i} className="relative pb-3 last:pb-0">
                      <div className="absolute left-[-14px] top-1 w-[7px] h-[7px] rounded-full" style={{ backgroundColor: ev.color, border: `2px solid ${COLORS.BG_PANEL}` }} />
                      <div className="text-[9px] text-slate-400">{ev.date || "Date unknown"}</div>
                      <div className="text-[11px] text-slate-200">{ev.label}</div>
                    </div>
                  ))}
                </div>
              );
            })()}
          </div>
        )}

        {activeTab === "relations" && (
          <div className="space-y-3">
            {groups.length === 0 && (
              <div className="text-[10px] text-slate-500 text-center py-4">
                No known relations found
              </div>
            )}
            {groups.map((group) => (
              <div key={group.label}>
                <h3 className="text-[9px] font-semibold text-violet-400 uppercase tracking-wider mb-1">
                  {group.label}
                </h3>
                <div className="space-y-0.5">
                  {group.persons.map((rel) => (
                    <button
                      key={rel.id}
                      onClick={() => onSelectPerson(rel.id)}
                      className="flex items-center gap-2 w-full text-left px-2 py-1.5 rounded hover:bg-slate-700/50 text-xs text-slate-300 group transition-colors"
                    >
                      <span
                        className="w-5 h-5 rounded-full flex items-center justify-center text-[7px] font-bold text-white shrink-0 overflow-hidden"
                        style={{
                          backgroundColor: rel.gender === "male" ? COLORS.MALE : rel.gender === "female" ? COLORS.FEMALE : COLORS.ACCENT,
                        }}
                      >
                        {(() => {
                          const relPerson = persons.find((px) => px.id === rel.id);
                          return relPerson?.photo_url ? (
                            <img src={relPerson.photo_url} alt="" className="w-full h-full object-cover" />
                          ) : rel.initials;
                        })()}
                      </span>
                      <div className="min-w-0 flex-1">
                        <span className="text-white text-[11px] block truncate">
                          {rel.name}
                        </span>
                        {rel.relationshipLabel && (
                          <span
                            className="text-[8px] font-medium"
                            style={{ color: COLORS.RELATION_LABEL_TEXT }}
                          >
                            {rel.relationshipLabel}
                          </span>
                        )}
                      </div>
                      <span className="text-slate-600 group-hover:text-slate-400 transition-colors">
                        &rarr;
                      </span>
                    </button>
                  ))}
                </div>
              </div>
            ))}

            {/* Relationship drawer: content counts */}
            {relationshipDrawer && viewerId && selectedPersonId && viewerId !== selectedPersonId && (
              <div className="pt-2 border-t border-slate-700/50">
                <h3 className="text-[9px] font-semibold text-violet-400 uppercase tracking-wider mb-1.5">
                  Shared Content
                </h3>
                <div className="flex gap-2 flex-wrap">
                  {relationshipDrawer.content.story_count > 0 && (
                    <span className="text-[9px] px-2 py-1 rounded bg-blue-500/10 text-blue-400">
                      {relationshipDrawer.content.story_count} stories
                    </span>
                  )}
                  {relationshipDrawer.content.recipe_count > 0 && (
                    <span className="text-[9px] px-2 py-1 rounded bg-green-500/10 text-green-400">
                      {relationshipDrawer.content.recipe_count} recipes
                    </span>
                  )}
                  {relationshipDrawer.content.migration_count > 0 && (
                    <span className="text-[9px] px-2 py-1 rounded bg-amber-500/10 text-amber-400">
                      {relationshipDrawer.content.migration_count} migrations
                    </span>
                  )}
                  {relationshipDrawer.content.story_count === 0 &&
                    relationshipDrawer.content.recipe_count === 0 &&
                    relationshipDrawer.content.migration_count === 0 && (
                    <span className="text-[9px] text-slate-500">No shared content</span>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default memo(FamilyExplorerInner);
