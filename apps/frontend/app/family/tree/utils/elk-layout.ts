import type { Node, Edge } from "@xyflow/react";
import type { ProcessedTree, FamilyUnit, UnitChild } from "./tree-processor";
import { NODE_DIMENSIONS, LAYOUT, COLORS } from "./constants";
import { computeDirectLineage } from "./helpers";

interface ElkLayoutResult {
  nodes: Node[];
  edges: Edge[];
}

interface SubtreeMeasure {
  unitId: string;
  unitWidth: number;
  children: SubtreeMeasure[];
  totalWidth: number;
  totalHeight: number;
}

function buildEdgeStyle(uc: UnitChild, isDirectLineage: boolean) {
  const eType = uc.relationType === "biological" ? "parentChild" : uc.relationType;
  const styleMap: Record<string, { stroke: string; strokeWidth: number; strokeDasharray: string | undefined }> = {
    parentChild: { stroke: COLORS.EDGE_PARENT_CHILD, strokeWidth: 2.5, strokeDasharray: undefined },
    adoptive: { stroke: COLORS.EDGE_ADOPTION, strokeWidth: 2, strokeDasharray: "6 3" },
    step: { stroke: COLORS.EDGE_GUARDIAN, strokeWidth: 1.5, strokeDasharray: "3 3" },
    guardian: { stroke: COLORS.EDGE_GUARDIAN, strokeWidth: 1.5, strokeDasharray: "8 4" },
  };
  const style = styleMap[eType] || styleMap.parentChild;
  return {
    stroke: style.stroke,
    strokeWidth: isDirectLineage ? 3 : style.strokeWidth,
    strokeDasharray: style.strokeDasharray,
  };
}

/* ──────────── Measure pass ──────────── */

function measureSubtree(
  unit: FamilyUnit,
  spouseUnitMap: Map<string, FamilyUnit>,
  visited: Set<string>,
): SubtreeMeasure {
  if (visited.has(unit.id)) {
    return { unitId: unit.id, unitWidth: 0, children: [], totalWidth: 0, totalHeight: 0 };
  }
  visited.add(unit.id);

  const sw = NODE_DIMENSIONS.PERSON_COMPACT.width;
  const mw = NODE_DIMENSIONS.MARRIAGE.width;
  const unitWidth = sw * 2 + mw + 40;

  const childMeasures: SubtreeMeasure[] = [];
  for (const uc of unit.children) {
    const childUnit = spouseUnitMap.get(uc.person.id);
    if (childUnit && childUnit.id !== unit.id && !visited.has(childUnit.id)) {
      childMeasures.push(measureSubtree(childUnit, spouseUnitMap, visited));
    }
  }

  const totalChildrenWidth = childMeasures.reduce((s, cm) => s + cm.totalWidth, 0)
    + Math.max(0, childMeasures.length - 1) * LAYOUT.SIBLING_GAP;

  const maxChildHeight = childMeasures.length > 0
    ? Math.max(...childMeasures.map((cm) => cm.totalHeight))
    : 0;

  const totalHeight = (childMeasures.length > 0 ? LAYOUT.RANK_SEPARATION + maxChildHeight : 0)
    + NODE_DIMENSIONS.PERSON_COMPACT.height + 10;

  return {
    unitId: unit.id,
    unitWidth,
    children: childMeasures,
    totalWidth: Math.max(unitWidth, totalChildrenWidth),
    totalHeight,
  };
}

/* ──────────── Placement pass ──────────── */

function placeSubtree(
  unit: FamilyUnit,
  centerX: number,
  topY: number,
  measure: SubtreeMeasure,
  spouseUnitMap: Map<string, FamilyUnit>,
  personMeasureMap: Map<string, SubtreeMeasure>,
  directLineage: Set<string>,
  nodes: Node[],
  edges: Edge[],
  placedPersonNodes: Set<string>,
): void {
  const sw = NODE_DIMENSIONS.PERSON_COMPACT.width;
  const mw = NODE_DIMENSIONS.MARRIAGE.width;
  const halfUnit = measure.unitWidth / 2;

  // ─── Place this unit's person nodes and marriage node ───
  const spouse1X = centerX - halfUnit;
  const marriageX = spouse1X + sw + 12;
  const spouse2X = marriageX + mw + 12;

  const unitIsDirectLineage = directLineage.has(unit.spouse1.id) || directLineage.has(unit.spouse2.id);

  placedPersonNodes.add(unit.spouse1.id);
  placedPersonNodes.add(unit.spouse2.id);

  nodes.push({
    id: unit.spouse1.id,
    type: "personNode",
    position: { x: spouse1X, y: topY },
    data: { personId: unit.spouse1.id, layoutMode: "fallback", isDirectLineage: directLineage.has(unit.spouse1.id) },
  });
  nodes.push({
    id: unit.marriageId,
    type: "marriageNode",
    position: { x: marriageX, y: topY + 10 },
    data: { marriageId: unit.marriageId, layoutMode: "fallback" },
  });
  nodes.push({
    id: unit.spouse2.id,
    type: "personNode",
    position: { x: spouse2X, y: topY },
    data: { personId: unit.spouse2.id, layoutMode: "fallback", isDirectLineage: directLineage.has(unit.spouse2.id) },
  });

  const linW = unitIsDirectLineage ? 3 : 1.5;
  edges.push({ id: `e-${unit.marriageId}-s1`, source: unit.spouse1.id, target: unit.marriageId, type: "smoothstep", style: { stroke: COLORS.EDGE_MARRIAGE, strokeWidth: linW, strokeDasharray: "0" } });
  edges.push({ id: `e-${unit.marriageId}-s2`, source: unit.marriageId, target: unit.spouse2.id, type: "smoothstep", style: { stroke: COLORS.EDGE_MARRIAGE, strokeWidth: linW, strokeDasharray: "0" } });

  // ─── Separate children into married (have their own unit) vs unmarried ───
  const marriedChildren: Array<{ uc: UnitChild; childMeasure: SubtreeMeasure }> = [];
  const unmarriedChildren: UnitChild[] = [];

  for (const uc of unit.children) {
    const cm = personMeasureMap.get(uc.person.id);
    if (cm && cm.totalWidth > 0 && spouseUnitMap.has(uc.person.id)) {
      marriedChildren.push({ uc, childMeasure: cm });
    } else {
      unmarriedChildren.push(uc);
    }
  }

  const childCount = marriedChildren.length + unmarriedChildren.length;
  if (childCount === 0) return;

  const childY = topY + LAYOUT.RANK_SEPARATION;

  // ─── Compute total width of married children subtrees ───
  const marriedWidth = marriedChildren.reduce((s, mc) => s + mc.childMeasure.totalWidth, 0)
    + Math.max(0, marriedChildren.length - 1) * LAYOUT.SIBLING_GAP;

  // ─── Compute total width of unmarried leaf children ───
  const unmarriedWidth = unmarriedChildren.length * sw
    + Math.max(0, unmarriedChildren.length - 1) * LAYOUT.SIBLING_GAP;

  // ─── Position married children (first, centered below marriage) ───
  // The whole children block is centered under the marriage node
  const childrenBlockWidth = Math.max(marriedWidth, unmarriedChildren.length > 0 ? unmarriedWidth : 0);
  const totalChildrenBlockWidth = marriedWidth > 0 && unmarriedWidth > 0
    ? childrenBlockWidth + LAYOUT.UNIT_GAP + unmarriedWidth
    : childrenBlockWidth;

  const blockStartX = marriageX + mw / 2 - totalChildrenBlockWidth / 2;

    if (marriedChildren.length > 0) {
      let childOriginX = blockStartX;
      for (const { uc, childMeasure } of marriedChildren) {
        const childUnit = spouseUnitMap.get(uc.person.id);
        if (!childUnit) continue;
        const subCenterX = childOriginX + childMeasure.totalWidth / 2;
        placeSubtree(childUnit, subCenterX, childY, childMeasure, spouseUnitMap, personMeasureMap, directLineage, nodes, edges, placedPersonNodes);
        childOriginX += childMeasure.totalWidth + LAYOUT.SIBLING_GAP;
      }
    }

  // ─── Position unmarried children ───
  if (unmarriedChildren.length > 0) {
    const unmarriedBlockX = marriedChildren.length > 0
      ? blockStartX + marriedWidth + LAYOUT.UNIT_GAP
      : blockStartX;

    unmarriedChildren.forEach((uc, idx) => {
      const cx = unmarriedBlockX + idx * (sw + LAYOUT.SIBLING_GAP);
      const childInLineage = directLineage.has(uc.person.id);
      nodes.push({
        id: uc.person.id,
        type: "personNode",
        position: { x: cx, y: childY },
        data: { personId: uc.person.id, layoutMode: "fallback", isDirectLineage: childInLineage },
      });
    });
  }

  // ─── Placeholder node for the marriage→child edge target ───
  // For married children, the edge goes to the child's person node within their own unit
  // For unmarried children, the edge goes to the child's leaf node
  // All children in the array get an edge from the marriage node
  const allChildren = [...marriedChildren.map((mc) => mc.uc), ...unmarriedChildren];
  allChildren.forEach((uc) => {
    const childInLineage = directLineage.has(uc.person.id);
    const style = buildEdgeStyle(uc, childInLineage);
    edges.push({
      id: `e-${unit.marriageId}-${uc.person.id}`,
      source: unit.marriageId,
      target: uc.person.id,
      type: "smoothstep",
      style,
    });
  });
}

/* ──────────── Top-level layout ──────────── */

function computeChristmasTreeLayout(
  tree: ProcessedTree,
  viewerId?: string | null,
  relationships?: import("../../../../services/family-tree").RelationshipDTO[],
): ElkLayoutResult {
  const nodes: Node[] = [];
  const edges: Edge[] = [];
  const sortedLayers = [...tree.layers].sort((a, b) => a.level - b.level);
  const sw = NODE_DIMENSIONS.PERSON_COMPACT.width;
  const mw = NODE_DIMENSIONS.MARRIAGE.width;
  const unitWidth = sw * 2 + mw + 40;

  const directLineage = (viewerId && relationships)
    ? computeDirectLineage(relationships, viewerId)
    : new Set<string>();

  // Build map: person_id → their own marriage unit (where they are spouse1 or spouse2)
  const spouseUnitMap = new Map<string, FamilyUnit>();
  for (const unit of tree.allUnits) {
    if (!unit.visible) continue;
    spouseUnitMap.set(unit.spouse1.id, unit);
    spouseUnitMap.set(unit.spouse2.id, unit);
  }

  // Find the viewer's unit (generation level) to anchor the tree
  let viewerUnit: FamilyUnit | undefined;
  if (viewerId) {
    viewerUnit = tree.allUnits.find(
      (u) => u.visible && (u.spouse1.id === viewerId || u.spouse2.id === viewerId),
    );
  }

  // Root units: use the topmost generation or viewer's generation as anchor
  const viewerGen = viewerUnit?.generation ?? null;
  const topLayerLevel = sortedLayers[0]?.level ?? 0;

  // Start from a generation that includes the viewer or their ancestors
  let startLevel = topLayerLevel;
  if (viewerGen !== null) {
    startLevel = Math.min(topLayerLevel, viewerGen - 2);
  }

  const rootLayer = sortedLayers.find((l) => l.level >= startLevel && l.units.some((u) => u.visible));
  if (!rootLayer) return { nodes, edges };

  const rootUnits = rootLayer.units.filter((u) => u.visible);
  if (rootUnits.length === 0) return { nodes, edges };

  // Measure all subtrees (first pass, no mutation)
  const visitedForMeasure = new Set<string>();
  const rootMeasures: SubtreeMeasure[] = [];
  const childMeasureMap = new Map<string, SubtreeMeasure>();

  const collectMeasures = (unit: FamilyUnit): SubtreeMeasure => {
    return measureSubtree(unit, spouseUnitMap, visitedForMeasure);
  };

  const flattenMeasures = (cm: SubtreeMeasure) => {
    childMeasureMap.set(cm.unitId, cm);
    for (const c of cm.children) flattenMeasures(c);
  };

  for (const unit of rootUnits) {
    const m = collectMeasures(unit);
    rootMeasures.push(m);
    flattenMeasures(m);
  }

  // Also map child person IDs to their unit's measure for lookup during placement
  const personMeasureMap = new Map<string, SubtreeMeasure>();
  for (const unit of tree.allUnits) {
    if (!unit.visible) continue;
    const m = childMeasureMap.get(unit.id);
    if (m) {
      personMeasureMap.set(unit.spouse1.id, m);
      personMeasureMap.set(unit.spouse2.id, m);
    }
  }

  // Position root units: center the direct lineage root, spread others symmetrically
  const totalRootsWidth = rootMeasures.reduce((s, rm) => s + rm.totalWidth, 0)
    + Math.max(0, rootMeasures.length - 1) * LAYOUT.UNIT_GAP;

  const marginX = Math.max(LAYOUT.MARGIN_X, 80);
  const globalStartX = marginX;

  // Find which root measure contains the viewer or their direct lineage
  let centerRootIdx = rootUnits.findIndex(
    (u) => (viewerUnit && (u.id === viewerUnit.id))
      || directLineage.has(u.spouse1.id)
      || directLineage.has(u.spouse2.id),
  );
  if (centerRootIdx < 0) {
    centerRootIdx = Math.floor(rootUnits.length / 2);
  }

  // Compute starting X for each root unit to center the direct lineage
  let currentX = globalStartX;
  const rootPositions: Array<{ unit: FamilyUnit; measure: SubtreeMeasure; x: number }> = [];

  for (let i = 0; i < rootUnits.length; i++) {
    const measure = rootMeasures[i];
    rootPositions.push({ unit: rootUnits[i], measure, x: currentX });
    currentX += measure.totalWidth + LAYOUT.UNIT_GAP;
  }

  const totalWidth = currentX - LAYOUT.UNIT_GAP - globalStartX;
  const canvasCenterX = globalStartX + totalWidth / 2;

  // Shift so that the center root unit is at the canvas center
  const centerRootPos = rootPositions[centerRootIdx];
  const centerRootCenterX = centerRootPos.x + centerRootPos.measure.totalWidth / 2;
  const shiftX = canvasCenterX - centerRootCenterX;

  const topY = LAYOUT.MARGIN_Y;

  // Placement pass
  const placedPersonNodes = new Set<string>();

  for (const { unit, measure, x } of rootPositions) {
    const unitCenterX = x + shiftX + measure.totalWidth / 2;
    placeSubtree(
      unit, unitCenterX, topY, measure,
      spouseUnitMap, personMeasureMap,
      directLineage, nodes, edges, placedPersonNodes,
    );
  }

  // Validation
  if (relationships && relationships.length > 0) {
    const warnings = validateLayout(nodes, edges, relationships, directLineage);
    if (warnings.length > 0) {
      console.warn(`[Layout Validation] ${warnings.length} warning(s):`);
      warnings.forEach((w) => console.warn("  ", w));
    }
  }

  return { nodes, edges };
}

/* ──────────── Validation (unchanged) ──────────── */

function validateLayout(
  nodes: Node[],
  edges: Edge[],
  relationships: import("../../../../services/family-tree").RelationshipDTO[],
  directLineage: Set<string>,
): string[] {
  const warnings: string[] = [];
  const personNodes = nodes.filter((n) => n.type === "personNode");
  const nodePos = new Map(personNodes.map((n) => [n.id, n.position]));
  const ndim = NODE_DIMENSIONS.PERSON_COMPACT;

  for (const n of personNodes) {
    if (!isFinite(n.position.x) || !isFinite(n.position.y)) {
      warnings.push(`[V1] Invalid position on node ${n.id}: (${n.position.x}, ${n.position.y})`);
    }
  }

  for (const rel of relationships) {
    const pPos = nodePos.get(rel.parent_id);
    const cPos = nodePos.get(rel.child_id);
    if (pPos && cPos && pPos.y >= cPos.y) {
      warnings.push(`[V2] Ancestor ${rel.parent_id} (y=${pPos.y}) not above descendant ${rel.child_id} (y=${cPos.y})`);
    }
  }

  const groupedByY = new Map<number, Node[]>();
  for (const n of personNodes) {
    const key = Math.round(n.position.y);
    if (!groupedByY.has(key)) groupedByY.set(key, []);
    groupedByY.get(key)!.push(n);
  }
  Array.from(groupedByY.entries()).forEach(([, group]) => {
    for (let i = 0; i < group.length; i++) {
      for (let j = i + 1; j < group.length; j++) {
        const a = group[i].position;
        const b = group[j].position;
        const overlapX = Math.abs(a.x - b.x) < ndim.width - 4;
        const overlapY = Math.abs(a.y - b.y) < ndim.height - 4;
        if (overlapX && overlapY) {
          warnings.push(`[V3] Node overlap: ${group[i].id} ↔ ${group[j].id}`);
        }
      }
    }
  });

  return warnings;
}

export async function computeElkLayout(
  tree: ProcessedTree,
  viewerId?: string | null,
  relationships?: import("../../../../services/family-tree").RelationshipDTO[],
): Promise<ElkLayoutResult> {
  return computeChristmasTreeLayout(tree, viewerId, relationships);
}
