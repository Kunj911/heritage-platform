export const NODE_DIMENSIONS = {
  PERSON_COMPACT: { width: 140, height: 52 },
  PERSON_EXPANDED: { width: 200, height: 88 },
  MARRIAGE: { width: 32, height: 32 },
  CHILDREN_CONNECTOR: { width: 2, height: 28 },
  GENERATION_LABEL: { width: 120, height: 24 },
} as const;

export const LAYOUT = {
  RANK_SEPARATION: 160,
  NODE_SEPARATION: 100,
  EDGE_SEPARATION: 24,
  GENERATION_GAP: 160,
  BRANCH_GAP: 160,
  SIBLING_GAP: 80,
  UNIT_GAP: 40,
  MARGIN_X: 80,
  MARGIN_Y: 80,
} as const;

export const COLORS = {
  MALE: "#3B82F6",
  FEMALE: "#EC4899",
  BRANCH_MAIN: "#10B981",
  BRANCH_PATERNAL: "#F59E0B",
  BRANCH_MATERNAL: "#8B5CF6",
  BRANCH_MARRIAGE: "#06B6D4",
  BRANCH_ADOPTION: "#F97316",
  GEN_BG_EVEN: "rgba(30, 41, 59, 0.3)",
  GEN_BG_ODD: "rgba(15, 23, 42, 0.5)",
  GEN_LABEL: "#64748B",
  ALIVE: "#22C55E",
  DECEASED: "#64748B",
  CARD_BG: "#1E293B",
  CARD_BORDER: "#475569",
  TEXT_PRIMARY: "#F1F5F9",
  TEXT_SECONDARY: "#94A3B8",
  TEXT_MUTED: "#64748B",
  HIGHLIGHT: "#F59E0B",
  ACCENT: "#8B5CF6",
  BG_CANVAS: "#0F172A",
  BG_PANEL: "#1E293B",
  RELATION_LABEL_BG: "rgba(15, 23, 42, 0.85)",
  RELATION_LABEL_TEXT: "#FBBF24",
  EDGE_PARENT_CHILD: "#475569",
  EDGE_MARRIAGE: "#64748B",
  EDGE_ADOPTION: "#F97316",
  EDGE_GUARDIAN: "#06B6D4",
  RELATION_SELF: "#F59E0B",
  RELATION_PARENT: "#3B82F6",
  RELATION_GRANDPARENT: "#8B5CF6",
  RELATION_SIBLING: "#22C55E",
  RELATION_CHILD: "#06B6D4",
  RELATION_UNCLE_AUNT: "#F97316",
  RELATION_COUSIN: "#14B8A6",
  RELATION_INLAW: "#EC4899",
  RELATION_SPOUSE: "#EC4899",
  RELATION_ANCESTOR: "#A855F7",
  RELATION_DESCENDANT: "#22D3EE",
} as const;

export const BRANCH_MAP: Record<string, string> = {
  "Main Branch": COLORS.BRANCH_MAIN,
  "Bade Dada's Family": COLORS.BRANCH_PATERNAL,
  "Chhote Dada's Family": COLORS.BRANCH_MATERNAL,
};

export function getBranchColor(branchName: string | null | undefined): string {
  if (!branchName) return COLORS.BRANCH_MAIN;
  return BRANCH_MAP[branchName] || COLORS.BRANCH_MARRIAGE;
}

export const ZOOM = {
  MIN: 0.05,
  MAX: 4,
  DEFAULT: 0.8,
  FIT_PADDING: 0.15,
  CENTER_ZOOM: 0.9,
} as const;

export const GEN_LABELS: Record<number, string> = {
  1: "Great Grandparents",
  2: "Grandparents",
  3: "Parents",
  4: "You & Siblings",
  5: "Children",
  6: "Grandchildren",
  7: "Great Grandchildren",
};

export interface RelationshipCategory {
  name: string;
  label: string;
  types: string[];
}

export const RELATIONSHIP_CATEGORIES: RelationshipCategory[] = [
  { name: "direct_ancestors", label: "Direct Ancestors", types: ["father", "mother", "paternal_grandfather", "paternal_grandmother", "maternal_grandfather", "maternal_grandmother", "great_grandparent", "ancestor"] },
  { name: "parents", label: "Parents", types: ["father", "mother"] },
  { name: "siblings", label: "Siblings", types: ["elder_brother", "elder_sister", "younger_brother", "younger_sister"] },
  { name: "children", label: "Children", types: ["son", "daughter"] },
  { name: "grandchildren", label: "Grandchildren", types: ["grandson", "granddaughter", "great_grandson", "great_granddaughter", "descendant"] },
  { name: "paternal_relatives", label: "Paternal Relatives", types: ["paternal_uncle_elder", "paternal_uncle_younger", "paternal_aunt", "paternal_grandfather", "paternal_grandmother"] },
  { name: "maternal_relatives", label: "Maternal Relatives", types: ["maternal_uncle", "maternal_aunt", "maternal_grandfather", "maternal_grandmother"] },
  { name: "uncles_aunts", label: "Uncles & Aunts", types: ["maternal_uncle", "maternal_aunt", "paternal_uncle_elder", "paternal_uncle_younger", "paternal_aunt"] },
  { name: "cousins", label: "Cousins", types: ["first_cousin", "first_cousin_once_removed", "second_cousin", "second_cousin_once_removed", "cousin"] },
  { name: "nieces_nephews", label: "Nieces & Nephews", types: ["nephew", "niece", "nibling"] },
  { name: "marriage_relations", label: "Marriage Relations", types: ["husband", "wife", "father_in_law", "mother_in_law", "child_in_law", "brother_in_law", "sister_in_law"] },
  { name: "extended_family", label: "Extended Family", types: [] },
];

const KINSHIP_PATTERNS: [RegExp, string][] = [
  [/^(Self|self|Me)$/i, COLORS.RELATION_SELF],
  [/Papa|Mummy|Father|Mother|Parent/i, COLORS.RELATION_PARENT],
  [/Dada|Dadi|Nana|Nani|Grandfather|Grandmother|Grandparent/i, COLORS.RELATION_GRANDPARENT],
  [/Bhai|Behen|Brother|Sister|Sibling/i, COLORS.RELATION_SIBLING],
  [/Beta|Beti|Son|Daughter|Child/i, COLORS.RELATION_CHILD],
  [/Chacha|Bua|Tau|Mama|Masi|Uncle|Aunt/i, COLORS.RELATION_UNCLE_AUNT],
  [/Cousin/i, COLORS.RELATION_COUSIN],
  [/Sasur|Saas|Saala|Saali|Jija|Nanad|Damad|Bahu|in.law|in_law/i, COLORS.RELATION_INLAW],
  [/Patni|Pati|Wife|Husband|Spouse/i, COLORS.RELATION_SPOUSE],
  [/Par.dada|Par.dadi|Great Grand|Ancestor/i, COLORS.RELATION_ANCESTOR],
  [/Pota|Poti|Grandson|Granddaughter|Descendant/i, COLORS.RELATION_DESCENDANT],
];

export function getRelationshipColor(relationshipLabel: string | null | undefined): string {
  if (!relationshipLabel) return COLORS.ACCENT;
  for (const [pattern, color] of KINSHIP_PATTERNS) {
    if (pattern.test(relationshipLabel)) return color;
  }
  return COLORS.ACCENT;
}
