import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";
import { getFullName, getLifespan, getInitials } from "../utils/layout";

interface Props {
  person: PersonDTO;
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
  onSelect: (id: string) => void;
  onClose: () => void;
}

const COLORS = {
  male: "#3B82F6",
  female: "#EC4899",
  text: "#F1F5F9",
  textMuted: "#94A3B8",
  textSecondary: "#CBD5E1",
  bgCard: "#334155",
  border: "#475569",
};

function getPersonRelations(
  personId: string,
  persons: PersonDTO[],
  relationships: RelationshipDTO[],
  marriages: MarriageDTO[],
) {
  const parents = relationships
    .filter((r) => r.child_id === personId)
    .map((r) => persons.find((p) => p.id === r.parent_id))
    .filter(Boolean) as PersonDTO[];

  const children = relationships
    .filter((r) => r.parent_id === personId)
    .map((r) => persons.find((p) => p.id === r.child_id))
    .filter(Boolean) as PersonDTO[];

  const spouses = marriages
    .filter(
      (m) => m.spouse_1_id === personId || m.spouse_2_id === personId,
    )
    .map((m) => ({
      person: persons.find(
        (p) =>
          p.id === (m.spouse_1_id === personId ? m.spouse_2_id : m.spouse_1_id),
      ),
      marriage: m,
    }))
    .filter((s) => s.person) as { person: PersonDTO; marriage: MarriageDTO }[];

  const siblings = relationships
    .filter((r) => r.child_id === personId)
    .flatMap((r) =>
      relationships
        .filter(
          (sr) => sr.parent_id === r.parent_id && sr.child_id !== personId,
        )
        .map((sr) => persons.find((p) => p.id === sr.child_id)),
    )
    .filter(
      (s, i, arr) => s && arr.findIndex((x) => x?.id === s?.id) === i,
    ) as PersonDTO[];

  return { parents, children, spouses, siblings };
}

export default function SidePanel({
  person,
  persons,
  relationships,
  marriages,
  onSelect,
  onClose,
}: Props) {
  const rels = getPersonRelations(
    person.id,
    persons,
    relationships,
    marriages,
  );

  return (
    <div className="w-72 bg-slate-800 border-l border-slate-700 overflow-y-auto shrink-0">
      <div className="p-4">
        <button
          onClick={onClose}
          className="text-xs text-slate-400 hover:text-white mb-3"
        >
          &larr; Close
        </button>

        <div className="flex items-center gap-3 mb-4">
          <div
            className="w-12 h-12 rounded-full flex items-center justify-center text-sm font-bold text-white shrink-0 overflow-hidden"
            style={{
              backgroundColor:
                person.gender === "male" ? COLORS.male : COLORS.female,
            }}
          >
            {person.photo_url ? (
              <img src={person.photo_url} alt="" className="w-full h-full object-cover" />
            ) : getInitials(person)}
          </div>
          <div>
            <h2 className="text-sm font-bold text-white">
              {getFullName(person)}
            </h2>
            {person.nickname && (
              <p className="text-[10px] italic text-slate-500">&ldquo;{person.nickname}&rdquo;</p>
            )}
            <p className="text-[10px] text-slate-400">
              {getLifespan(person)}
            </p>
          </div>
        </div>

        <div className="space-y-2 text-xs text-slate-300 mb-4">
          {person.gender && (
            <div className="flex justify-between">
              <span className="text-slate-500">Gender</span>
              <span className="capitalize">{person.gender}</span>
            </div>
          )}
          {person.generation_level !== null && (
            <div className="flex justify-between">
              <span className="text-slate-500">Generation</span>
              <span>{person.generation_level}</span>
            </div>
          )}
          {person.native_village && (
            <div className="flex justify-between">
              <span className="text-slate-500">Native Village</span>
              <span>{person.native_village}</span>
            </div>
          )}
          {person.living_status !== undefined && (
            <div className="flex justify-between">
              <span className="text-slate-500">Status</span>
              <span>{person.living_status ? "Living" : "Deceased"}</span>
            </div>
          )}
        </div>

        {person.biography && (
          <p className="text-[11px] text-slate-400 leading-relaxed mb-4 italic border-t border-slate-700 pt-3">
            {person.biography}
          </p>
        )}

        <div className="space-y-3">
          {rels.spouses.length > 0 && (
            <div>
              <h3 className="text-[10px] font-semibold text-violet-400 uppercase tracking-wider mb-1.5">
                Spouse
                {rels.spouses.length > 1 ? "s" : ""}
              </h3>
              {rels.spouses.map((s, i) => (
                <button
                  key={i}
                  onClick={() => onSelect(s.person.id)}
                  className="flex items-center gap-2 w-full text-left px-2 py-1.5 rounded hover:bg-slate-700 text-xs text-slate-300"
                >
                  <span
                    className={`w-5 h-5 rounded-full flex items-center justify-center text-[8px] font-bold text-white overflow-hidden ${
                      s.person.gender === "male"
                        ? "bg-blue-500"
                        : "bg-pink-500"
                    }`}
                  >
                    {s.person.photo_url ? (
                      <img src={s.person.photo_url} alt="" className="w-full h-full object-cover" />
                    ) : getInitials(s.person)}
                  </span>
                  <div>
                    <span className="text-white">
                      {getFullName(s.person)}
                    </span>
                    <span className="text-slate-500 ml-1">
                      ({s.marriage.status})
                    </span>
                  </div>
                </button>
              ))}
            </div>
          )}

          {rels.parents.length > 0 && (
            <div>
              <h3 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                Parents
              </h3>
              {rels.parents.map((p, i) => (
                <button
                  key={i}
                  onClick={() => onSelect(p.id)}
                  className="flex items-center gap-2 w-full text-left px-2 py-1.5 rounded hover:bg-slate-700 text-xs text-slate-300"
                >
                  <span
                    className={`w-5 h-5 rounded-full flex items-center justify-center text-[8px] font-bold text-white overflow-hidden ${
                      p.gender === "male" ? "bg-blue-500" : "bg-pink-500"
                    }`}
                  >
                    {p.photo_url ? (
                      <img src={p.photo_url} alt="" className="w-full h-full object-cover" />
                    ) : getInitials(p)}
                  </span>
                  <span>{getFullName(p)}</span>
                </button>
              ))}
            </div>
          )}

          {rels.children.length > 0 && (
            <div>
              <h3 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                Children
              </h3>
              {rels.children.map((c, i) => (
                <button
                  key={i}
                  onClick={() => onSelect(c.id)}
                  className="flex items-center gap-2 w-full text-left px-2 py-1.5 rounded hover:bg-slate-700 text-xs text-slate-300"
                >
                  <span
                    className={`w-5 h-5 rounded-full flex items-center justify-center text-[8px] font-bold text-white overflow-hidden ${
                      c.gender === "male" ? "bg-blue-500" : "bg-pink-500"
                    }`}
                  >
                    {c.photo_url ? (
                      <img src={c.photo_url} alt="" className="w-full h-full object-cover" />
                    ) : getInitials(c)}
                  </span>
                  <span>{getFullName(c)}</span>
                </button>
              ))}
            </div>
          )}

          {rels.siblings.length > 0 && (
            <div>
              <h3 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-1.5">
                Siblings
              </h3>
              {rels.siblings.map((s, i) => (
                <button
                  key={i}
                  onClick={() => onSelect(s.id)}
                  className="flex items-center gap-2 w-full text-left px-2 py-1.5 rounded hover:bg-slate-700 text-xs text-slate-300"
                >
                  <span
                    className={`w-5 h-5 rounded-full flex items-center justify-center text-[8px] font-bold text-white overflow-hidden ${
                      s.gender === "male" ? "bg-blue-500" : "bg-pink-500"
                    }`}
                  >
                    {s.photo_url ? (
                      <img src={s.photo_url} alt="" className="w-full h-full object-cover" />
                    ) : getInitials(s)}
                  </span>
                  <span>{getFullName(s)}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
