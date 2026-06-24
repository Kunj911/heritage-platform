import { useState, useEffect, useCallback } from "react";
import type { Node, Edge } from "@xyflow/react";
import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";
import { processTree } from "../utils/tree-processor";
import { computeElkLayout } from "../utils/elk-layout";
import type { ProcessedTree } from "../utils/tree-processor";

interface UseTreeLayoutResult {
  nodes: Node[];
  edges: Edge[];
  processedTree: ProcessedTree | null;
  isComputing: boolean;
  error: string | null;
  recompute: () => Promise<void>;
}

export function useTreeLayout(
  persons: PersonDTO[],
  relationships: RelationshipDTO[],
  marriages: MarriageDTO[],
  viewerId?: string | null,
  expandedGenerations?: Set<number>,
): UseTreeLayoutResult {
  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [processedTree, setProcessedTree] = useState<ProcessedTree | null>(null);
  const [isComputing, setIsComputing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const compute = useCallback(async () => {
    if (persons.length === 0) {
      setNodes([]);
      setEdges([]);
      setProcessedTree(null);
      return;
    }

    setIsComputing(true);
    setError(null);

    try {
      const tree = processTree(persons, relationships, marriages, viewerId, expandedGenerations);
      setProcessedTree(tree);

      const result = await computeElkLayout(tree, viewerId, relationships);
      setNodes(result.nodes);
      setEdges(result.edges);
    } catch (err: any) {
      setError(err.message || "Layout computation failed");
      setNodes([]);
      setEdges([]);
    } finally {
      setIsComputing(false);
    }
  }, [persons, relationships, marriages, viewerId, expandedGenerations]);

  useEffect(() => {
    compute();
  }, [compute]);

  return { nodes, edges, processedTree, isComputing, error, recompute: compute };
}
