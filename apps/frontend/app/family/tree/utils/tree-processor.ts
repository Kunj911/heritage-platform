import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";

export interface UnitChild {
  person: PersonDTO;
  relationType: "biological" | "adoptive" | "step" | "guardian";
}

export interface FamilyUnit {
  id: string;
  marriageId: string;
  marriage: MarriageDTO;
  spouse1: PersonDTO;
  spouse2: PersonDTO;
  children: UnitChild[];
  generation: number;
  branch: string | null;
  branchType: "main" | "paternal" | "maternal" | "marriage" | "adoption";
  visible: boolean;
}

export interface GenerationLayer {
  level: number;
  label: string;
  units: FamilyUnit[];
  personIds: Set<string>;
}

export interface BranchGroup {
  name: string;
  color: string;
  type: string;
  layers: GenerationLayer[];
}

export interface PersonRelations {
  parents: PersonDTO[];
  children: PersonDTO[];
  spouses: PersonDTO[];
  siblings: PersonDTO[];
}

export interface ProcessedTree {
  layers: GenerationLayer[];
  allUnits: FamilyUnit[];
  personUnitMap: Map<string, FamilyUnit>;
  unconnected: PersonDTO[];
  rootPerson: PersonDTO | null;
  genRange: { min: number; max: number };
  totalPersons: number;
  totalUnits: number;
}

export function getPersonRelations(
  personId: string,
  persons: PersonDTO[],
  relationships: RelationshipDTO[],
  marriages: MarriageDTO[],
): PersonRelations {
  const personMap = new Map(persons.map((p) => [p.id, p]));
  const parents = relationships
    .filter((r) => r.child_id === personId)
    .map((r) => personMap.get(r.parent_id))
    .filter((p): p is PersonDTO => p !== undefined);
  const children = relationships
    .filter((r) => r.parent_id === personId)
    .map((r) => personMap.get(r.child_id))
    .filter((p): p is PersonDTO => p !== undefined);
  const spouses = marriages
    .filter((m) => m.spouse_1_id === personId || m.spouse_2_id === personId)
    .map((m) => {
      const sid = m.spouse_1_id === personId ? m.spouse_2_id : m.spouse_1_id;
      return personMap.get(sid);
    })
    .filter((p): p is PersonDTO => p !== undefined);
  const parentIds = parents.map((p) => p.id);
  const siblings = relationships
    .filter((r) => parentIds.includes(r.parent_id) && r.child_id !== personId)
    .map((r) => personMap.get(r.child_id))
    .filter((p): p is PersonDTO => p !== undefined)
    .filter((p, i, a) => a.findIndex((x) => x.id === p.id) === i);
  return { parents, children, spouses, siblings };
}

export function getDefaultExpandedGenerations(
  viewerId?: string | null,
  persons?: PersonDTO[],
): Set<number> {
  if (!viewerId || !persons) return new Set<number>();
  const rootPerson = persons.find(p => p.id === viewerId);
  if (!rootPerson || rootPerson.generation_level === null) return new Set<number>();
  const rg = rootPerson.generation_level;
  const set = new Set<number>();
  set.add(rg);       // User + Siblings
  if (rg - 1 >= 0) set.add(rg - 1);  // Parents
  if (rg - 2 >= 0) set.add(rg - 2);  // Grandparents
  if (rg + 1 >= 0) set.add(rg + 1);  // Children
  return set;
}

export function processTree(
  persons: PersonDTO[],
  relationships: RelationshipDTO[],
  marriages: MarriageDTO[],
  viewerId?: string | null,
  expandedGenerations?: Set<number>,
): ProcessedTree {
  const personMap = new Map(persons.map((p) => [p.id, p]));
  const unitMap = new Map<string, FamilyUnit>();
  const unitsInGen = new Map<number, FamilyUnit[]>();

  marriages.forEach((m) => {
    const s1 = personMap.get(m.spouse_1_id);
    const s2 = personMap.get(m.spouse_2_id);
    if (!s1 || !s2) return;
    const childMap = new Map<string, UnitChild>();
    relationships
      .filter((r) => r.parent_id === m.spouse_1_id || r.parent_id === m.spouse_2_id)
      .forEach((r) => {
        const p = personMap.get(r.child_id);
        if (p && !childMap.has(r.child_id)) {
          childMap.set(r.child_id, { person: p, relationType: r.relationship_type });
        }
      });
    const children = Array.from(childMap.values());
    const gen = Math.min(
      s1.generation_level ?? 0,
      s2.generation_level ?? 0,
      ...children.map((c) => c.person.generation_level ?? 0),
    );
    const branch = s1.branch_name || s2.branch_name || null;
    let branchType: FamilyUnit["branchType"] = "main";
    if (branch?.toLowerCase().includes("paternal") || branch?.toLowerCase().includes("bade")) {
      branchType = "paternal";
    } else if (branch?.toLowerCase().includes("maternal") || branch?.toLowerCase().includes("chhote")) {
      branchType = "maternal";
    } else if (branch?.toLowerCase().includes("adopt")) {
      branchType = "adoption";
    } else if (branch && branch !== "Main Branch") {
      branchType = "marriage";
    }
    const unit: FamilyUnit = {
      id: m.id,
      marriageId: m.id,
      marriage: m,
      spouse1: s1,
      spouse2: s2,
      children,
      generation: gen === Infinity ? 0 : gen,
      branch,
      branchType,
      visible: !expandedGenerations || expandedGenerations.has(gen),
    };
    unitMap.set(m.id, unit);
    const existing = unitsInGen.get(gen) || [];
    existing.push(unit);
    unitsInGen.set(gen, existing);
  });

  const allUnits = Array.from(unitMap.values());
  const genLevels = Array.from(unitsInGen.keys()).sort((a, b) => a - b);

  const genLabels: Record<number, string> = {
    1: "Great Grandparents",
    2: "Grandparents",
    3: "Parents & Siblings",
    4: "You & Siblings",
    5: "Children",
    6: "Grandchildren",
    7: "Great Grandchildren",
  };

  const layers: GenerationLayer[] = genLevels.map((level) => ({
    level,
    label: genLabels[level] || `Generation ${level}`,
    units: unitsInGen.get(level) || [],
    personIds: new Set(
      (unitsInGen.get(level) || []).flatMap((u) => [
        u.spouse1.id,
        u.spouse2.id,
        ...u.children.map((c) => c.person.id),
      ]),
    ),
  }));

  const connectedIds = new Set<string>();
  allUnits.forEach((u) => {
    connectedIds.add(u.spouse1.id);
    connectedIds.add(u.spouse2.id);
    u.children.forEach((c) => connectedIds.add(c.person.id));
  });

  const unconnected = persons.filter((p) => !connectedIds.has(p.id));

  const personUnitMap = new Map<string, FamilyUnit>();
  allUnits.forEach((u) => {
    personUnitMap.set(u.spouse1.id, u);
    personUnitMap.set(u.spouse2.id, u);
    u.children.forEach((c) => personUnitMap.set(c.person.id, u));
  });

  let rootPerson: PersonDTO | null = null;
  if (viewerId) {
    rootPerson = personMap.get(viewerId) || null;
  }
  if (!rootPerson && persons.length > 0) {
    rootPerson = persons.find((p) => p.generation_level === 4)
      || persons.find((p) => p.generation_level === 3)
      || persons[0];
  }

  return {
    layers,
    allUnits,
    personUnitMap,
    unconnected,
    rootPerson,
    genRange: { min: genLevels[0] || 0, max: genLevels[genLevels.length - 1] || 0 },
    totalPersons: persons.length,
    totalUnits: allUnits.length,
  };
}


