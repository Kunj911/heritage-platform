import dagre from "dagre";
import type { Node, Edge } from "@xyflow/react";
import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";

export interface GraphData {
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
}

export interface LayoutResult {
  nodes: Node[];
  edges: Edge[];
}

const BRANCH_COLORS: Record<string, string> = {
  "Main Branch": "#10B981",
  "Bade Dada's Family": "#F59E0B",
  "Chhote Dada's Family": "#8B5CF6",
};

export function computeLayout(data: GraphData): LayoutResult {
  const g = new dagre.graphlib.Graph();
  g.setGraph({
    rankdir: "TB",
    nodesep: 50,
    ranksep: 100,
    edgesep: 30,
    marginx: 40,
    marginy: 40,
  });
  g.setDefaultEdgeLabel(() => ({}));

  const personBranch = new Map<string, string>();
  data.persons.forEach((p) => {
    if (p.branch_name) personBranch.set(p.id, p.branch_name);
  });

  const personToMarriage = new Map<string, string>();

  data.marriages.forEach((m, i) => {
    const mid = `__m${m.id}__`;
    personToMarriage.set(m.spouse_1_id, mid);
    personToMarriage.set(m.spouse_2_id, mid);
    g.setNode(mid, {
      label: "",
      width: 1,
      height: 1,
      marriage: m,
      spouse1Id: m.spouse_1_id,
      spouse2Id: m.spouse_2_id,
    });
  });

  data.persons.forEach((p) => {
    g.setNode(p.id, {
      label: p.first_name,
      width: 160,
      height: 70,
      person: p,
    });
  });

  data.relationships.forEach((r) => {
    const mid = personToMarriage.get(r.parent_id);
    if (mid) {
      g.setEdge(mid, r.child_id, {});
    } else {
      g.setEdge(r.parent_id, r.child_id, {});
    }
  });

  dagre.layout(g);

  const nodes: Node[] = [];
  const edges: Edge[] = [];

  data.persons.forEach((p) => {
    const dn = g.node(p.id);
    if (!dn) return;
    nodes.push({
      id: p.id,
      type: "personNode",
      position: { x: dn.x - 80, y: dn.y - 35 },
      data: { person: p },
    });
  });

  data.marriages.forEach((m) => {
    const mid = `__m${m.id}__`;
    const dn = g.node(mid);
    const spouse1Node = g.node(m.spouse_1_id);
    const spouse2Node = g.node(m.spouse_2_id);
    if (!dn || !spouse1Node || !spouse2Node) return;

    const mx = (spouse1Node.x + spouse2Node.x) / 2;
    const my = Math.min(spouse1Node.y, spouse2Node.y) - 15;
    nodes.push({
      id: mid,
      type: "marriageNode",
      position: { x: mx - 10, y: my - 10 },
      data: {
        marriage: m,
        spouse1Id: m.spouse_1_id,
        spouse2Id: m.spouse_2_id,
      },
    });

    const s1Branch = personBranch.get(m.spouse_1_id);
    const mBranchColor = s1Branch ? BRANCH_COLORS[s1Branch] : undefined;
    edges.push({
      id: `s1-${m.id}`,
      source: m.spouse_1_id,
      target: mid,
      type: "marriageSpouse",
      data: {},
      style: { stroke: mBranchColor || "#475569", strokeWidth: 1.5, strokeDasharray: "4 2" },
    });
    edges.push({
      id: `s2-${m.id}`,
      source: m.spouse_2_id,
      target: mid,
      type: "marriageSpouse",
      data: {},
      style: { stroke: mBranchColor || "#475569", strokeWidth: 1.5, strokeDasharray: "4 2" },
    });
  });

  data.relationships.forEach((r) => {
    const mid = personToMarriage.get(r.parent_id);
    const sourceId = mid || r.parent_id;
    const branch = personBranch.get(r.child_id);
    const branchColor = branch ? BRANCH_COLORS[branch] : undefined;
    edges.push({
      id: `rel-${r.id}`,
      source: sourceId,
      target: r.child_id,
      type: "parentChild",
      data: { relationshipType: r.relationship_type, branchColor },
      style: branchColor ? { stroke: branchColor, strokeWidth: 2 } : undefined,
    });
  });

  return { nodes, edges };
}

export function findAncestors(
  rels: RelationshipDTO[],
  personId: string,
): Set<string> {
  const result = new Set<string>();
  const queue = [personId];
  while (queue.length > 0) {
    const current = queue.pop()!;
    rels
      .filter((r) => r.child_id === current)
      .forEach((r) => {
        if (!result.has(r.parent_id)) {
          result.add(r.parent_id);
          queue.push(r.parent_id);
        }
      });
  }
  return result;
}

export function findDescendants(
  rels: RelationshipDTO[],
  personId: string,
): Set<string> {
  const result = new Set<string>();
  const queue = [personId];
  while (queue.length > 0) {
    const current = queue.pop()!;
    rels
      .filter((r) => r.parent_id === current)
      .forEach((r) => {
        if (!result.has(r.child_id)) {
          result.add(r.child_id);
          queue.push(r.child_id);
        }
      });
  }
  return result;
}

export function getPersonById(ps: PersonDTO[], id: string) {
  return ps.find((p) => p.id === id);
}

export function getFullName(p: PersonDTO) {
  return `${p.first_name}${p.middle_name ? " " + p.middle_name : ""} ${p.last_name || ""}`.trim();
}

export function getLifespan(p: PersonDTO) {
  if (p.date_of_birth && p.date_of_death)
    return `(${new Date(p.date_of_birth).getFullYear()}-${new Date(p.date_of_death).getFullYear()})`;
  if (p.birth_year)
    return p.death_year ? `(${p.birth_year}-${p.death_year})` : `(b.${p.birth_year})`;
  return p.living_status ? "(Living)" : "";
}

export function getInitials(p: PersonDTO) {
  return (p.first_name[0] + (p.last_name?.[0] ?? "")).toUpperCase();
}
