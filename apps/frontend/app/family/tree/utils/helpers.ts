import type { PersonDTO, RelationshipDTO } from "../../../../services/family-tree";

export function getPersonById(persons: PersonDTO[], id: string): PersonDTO | undefined {
  return persons.find((p) => p.id === id);
}

export function getFullName(p: PersonDTO): string {
  return `${p.first_name}${p.middle_name ? " " + p.middle_name : ""} ${p.last_name || ""}`.trim();
}

export function getInitials(p: PersonDTO): string {
  return (p.first_name[0] + (p.last_name?.[0] ?? "")).toUpperCase();
}

export function getLifespan(p: PersonDTO): string {
  if (p.date_of_birth && p.date_of_death)
    return `${new Date(p.date_of_birth).getFullYear()}-${new Date(p.date_of_death).getFullYear()}`;
  if (p.birth_year) return p.death_year ? `${p.birth_year}-${p.death_year}` : `b.${p.birth_year}`;
  return p.living_status ? "Living" : "";
}

export function getShortLifespan(p: PersonDTO): string {
  if (p.birth_year) return p.death_year ? `${p.birth_year}-${p.death_year}` : `b.${p.birth_year}`;
  return "";
}

export function findAncestors(rels: RelationshipDTO[], personId: string): Set<string> {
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

export function findDescendants(rels: RelationshipDTO[], personId: string): Set<string> {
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

export function findSiblings(rels: RelationshipDTO[], personId: string): Set<string> {
  const parentIds = rels.filter((r) => r.child_id === personId).map((r) => r.parent_id);
  return new Set(
    rels
      .filter((r) => parentIds.includes(r.parent_id) && r.child_id !== personId)
      .map((r) => r.child_id),
  );
}

export function findPathBetween(
  rels: RelationshipDTO[],
  fromId: string,
  toId: string,
): Set<string> {
  if (fromId === toId) return new Set([fromId]);
  const parentMap = new Map<string, string[]>();
  for (const r of rels) {
    if (!parentMap.has(r.child_id)) parentMap.set(r.child_id, []);
    parentMap.get(r.child_id)!.push(r.parent_id);
  }
  const visited = new Set<string>([fromId]);
  const queue: string[][] = [[fromId]];
  while (queue.length > 0) {
    const path = queue.shift()!;
    const current = path[path.length - 1];
    for (const parent of parentMap.get(current) || []) {
      if (parent === toId) return new Set([...path, parent]);
      if (!visited.has(parent)) {
        visited.add(parent);
        queue.push([...path, parent]);
      }
    }
  }
  return new Set<string>();
}

export function findShortestPath(
  rels: RelationshipDTO[],
  fromId: string,
  toId: string,
): string[] {
  if (fromId === toId) return [fromId];
  const graph = new Map<string, string[]>();
  for (const r of rels) {
    if (!graph.has(r.parent_id)) graph.set(r.parent_id, []);
    graph.get(r.parent_id)!.push(r.child_id);
    if (!graph.has(r.child_id)) graph.set(r.child_id, []);
    graph.get(r.child_id)!.push(r.parent_id);
  }
  const visited = new Set<string>([fromId]);
  const prev = new Map<string, string | null>([[fromId, null]]);
  const queue: string[] = [fromId];
  while (queue.length > 0) {
    const current = queue.shift()!;
    if (current === toId) {
      const path: string[] = [];
      let node: string | null = toId;
      while (node !== null) {
        path.unshift(node);
        node = prev.get(node) ?? null;
      }
      return path;
    }
    for (const neighbor of graph.get(current) || []) {
      if (!visited.has(neighbor)) {
        visited.add(neighbor);
        prev.set(neighbor, current);
        queue.push(neighbor);
      }
    }
  }
  return [];
}

export function computeDirectLineage(
  relationships: RelationshipDTO[],
  viewerId: string,
): Set<string> {
  const lineage = new Set<string>([viewerId]);
  findAncestors(relationships, viewerId).forEach((id) => lineage.add(id));
  findDescendants(relationships, viewerId).forEach((id) => lineage.add(id));
  return lineage;
}

export function computeGenerationRange(persons: PersonDTO[]): { min: number; max: number } {
  let min = Infinity;
  let max = -Infinity;
  persons.forEach((p) => {
    if (p.generation_level !== null && p.generation_level !== undefined) {
      if (p.generation_level < min) min = p.generation_level;
      if (p.generation_level > max) max = p.generation_level;
    }
  });
  if (!isFinite(min)) return { min: 0, max: 0 };
  return { min, max };
}
