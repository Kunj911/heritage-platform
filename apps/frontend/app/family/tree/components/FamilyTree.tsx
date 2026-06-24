"use client";

import { useEffect, useCallback, useState, useRef } from "react";
import {
  ReactFlow,
  Background,
  BackgroundVariant,
  useNodesState,
  useEdgesState,
  useReactFlow,
  type Node,
  type Edge,
  type NodeMouseHandler,
  SelectionMode,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import type { PersonDTO, RelationshipDTO, MarriageDTO } from "../../../../services/family-tree";
import { useFamilyTreeStore } from "../../../../stores/family-tree";
import { useTreeLayout } from "../hooks/useTreeLayout";
import { findAncestors, findDescendants, findPathBetween } from "../utils/helpers";
import { COLORS, ZOOM, GEN_LABELS } from "../utils/constants";
import PersonNode from "./PersonNode";
import MarriageNode from "./MarriageNode";
import ControlsPanel from "./ControlsPanel";
import SearchBar from "./SearchBar";

const nodeTypes = { personNode: PersonNode, marriageNode: MarriageNode };

const defaultEdgeOptions = {
  style: { stroke: COLORS.EDGE_PARENT_CHILD, strokeWidth: 2 },
  type: "smoothstep",
  animated: false,
};

interface FamilyTreeProps {
  persons: PersonDTO[];
  relationships: RelationshipDTO[];
  marriages: MarriageDTO[];
  onSelectPerson: (id: string) => void;
}

export default function FamilyTreeView({
  persons,
  relationships,
  marriages,
  onSelectPerson,
}: FamilyTreeProps) {
  const viewerId = useFamilyTreeStore((s) => s.viewerId);
  const selectedPersonId = useFamilyTreeStore((s) => s.selectedPersonId);
  const hoveredPersonId = useFamilyTreeStore((s) => s.hoveredPersonId);
  const setHoveredPersonId = useFamilyTreeStore((s) => s.setHoveredPersonId);
  const focusMode = useFamilyTreeStore((s) => s.focusMode);
  const showFilters = useFamilyTreeStore((s) => s.showFilters);
  const expandedGenerations = useFamilyTreeStore((s) => s.expandedGenerations);
  const toggleGeneration = useFamilyTreeStore((s) => s.toggleGeneration);

  const reactFlow = useReactFlow();
  const [isComputing, setIsComputing] = useState(true);

  const { nodes: layoutNodes, edges: layoutEdges, isComputing: layoutComputing, processedTree } =
    useTreeLayout(persons, relationships, marriages, viewerId, expandedGenerations);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const initialFitDone = useRef(false);

  useEffect(() => {
    if (layoutNodes.length > 0 || layoutEdges.length > 0) {
      setNodes(layoutNodes);
      setEdges(layoutEdges);
      setIsComputing(false);
    } else if (!layoutComputing) {
      setIsComputing(false);
    } else {
      setIsComputing(true);
    }
  }, [layoutNodes, layoutEdges, layoutComputing, setNodes, setEdges]);

  // Center on root person once on initial load
  useEffect(() => {
    if (!isComputing && !initialFitDone.current && nodes.length > 0 && viewerId) {
      setTimeout(() => {
        const rootNode = reactFlow.getNode(viewerId);
        if (rootNode) {
          reactFlow.setCenter(rootNode.position.x + 70, rootNode.position.y + 26, {
            zoom: ZOOM.DEFAULT,
            duration: 600,
          });
        } else {
          reactFlow.fitView({ padding: ZOOM.FIT_PADDING, duration: 600 });
        }
        initialFitDone.current = true;
      }, 150);
    }
  }, [isComputing, nodes.length, viewerId, reactFlow]);

  // Focus mode: dim non-ancestor/descendant/path nodes
  useEffect(() => {
    if (!focusMode || !selectedPersonId || relationships.length === 0) {
      setNodes((nds) => nds.map((n) => ({ ...n, data: { ...n.data, highlightState: "normal" } })));
      return;
    }
    const ancestors = findAncestors(relationships, selectedPersonId);
    const descendants = findDescendants(relationships, selectedPersonId);
    const rootPath = viewerId ? findPathBetween(relationships, selectedPersonId, viewerId) : new Set<string>();
    const highlightSet = new Set([selectedPersonId]);
    ancestors.forEach((id) => highlightSet.add(id));
    descendants.forEach((id) => highlightSet.add(id));
    rootPath.forEach((id) => highlightSet.add(id));
    setNodes((nds) =>
      nds.map((n) => {
        if (n.type !== "personNode") return n;
        return { ...n, data: { ...n.data, highlightState: highlightSet.has(n.id) ? "normal" : "dimmed" } };
      }),
    );
  }, [focusMode, selectedPersonId, viewerId, relationships, setNodes]);

  // Hover highlight: show ancestors/descendants
  useEffect(() => {
    const highlightId = hoveredPersonId || selectedPersonId;
    if (!highlightId || relationships.length === 0 || focusMode) return;
    const ancestors = findAncestors(relationships, highlightId);
    const descendants = findDescendants(relationships, highlightId);
    setNodes((nds) =>
      nds.map((n) => {
        if (n.type !== "personNode") return n;
        let state = "dimmed";
        if (n.id === highlightId) state = "selected";
        else if (ancestors.has(n.id)) state = "ancestor";
        else if (descendants.has(n.id)) state = "descendant";
        else state = "dimmed";
        return { ...n, data: { ...n.data, highlightState: state } };
      }),
    );
    const hs = new Set([highlightId]);
    Array.from(ancestors).forEach((id) => hs.add(id));
    Array.from(descendants).forEach((id) => hs.add(id));
    setEdges((eds) =>
      eds.map((e) => ({
        ...e,
        style: {
          ...e.style,
          opacity: e.source && hs.has(e.source as string) && e.target && hs.has(e.target as string) ? 1 : 0.12,
        },
      })),
    );
  }, [hoveredPersonId, selectedPersonId, relationships, focusMode, setNodes, setEdges]);

  // Clear highlight
  useEffect(() => {
    if (!hoveredPersonId && !selectedPersonId) {
      setNodes((nds) => nds.map((n) => ({ ...n, data: { ...n.data, highlightState: "normal" } })));
      setEdges((eds) => eds.map((e) => ({ ...e, style: { ...e.style, opacity: 1 } })));
    }
  }, [hoveredPersonId, selectedPersonId, setNodes, setEdges]);

  const onNodeClick: NodeMouseHandler = useCallback(
    (_event, node: Node) => {
      if (node.type === "personNode") onSelectPerson(node.id);
    },
    [onSelectPerson],
  );

  const onNodeMouseEnter: NodeMouseHandler = useCallback(
    (_event, node: Node) => {
      if (node.type === "personNode") setHoveredPersonId(node.id);
    },
    [setHoveredPersonId],
  );

  const onNodeMouseLeave: NodeMouseHandler = useCallback(() => {
    setHoveredPersonId(null);
  }, [setHoveredPersonId]);

  const handleFitView = useCallback(() => {
    reactFlow.fitView({ padding: ZOOM.FIT_PADDING, duration: 500 });
  }, [reactFlow]);

  const handleCenterRoot = useCallback(() => {
    const targetId = selectedPersonId || viewerId;
    if (targetId) {
      const node = reactFlow.getNode(targetId);
      if (node) {
        reactFlow.setCenter(node.position.x + 70, node.position.y + 26, {
          zoom: ZOOM.CENTER_ZOOM,
          duration: 500,
        });
      }
    }
  }, [reactFlow, selectedPersonId, viewerId]);

  const handleSearchSelect = useCallback(
    (id: string) => {
      onSelectPerson(id);
      const node = reactFlow.getNode(id);
      if (node) {
        reactFlow.setCenter(node.position.x + 70, node.position.y + 26, {
          zoom: ZOOM.CENTER_ZOOM,
          duration: 500,
        });
      }
    },
    [onSelectPerson, reactFlow],
  );

  if (isComputing) {
    return (
      <div className="flex-1 flex items-center justify-center" style={{ backgroundColor: COLORS.BG_CANVAS }}>
        <div className="text-center">
          <div className="inline-block w-8 h-8 border-2 border-amber-500 border-t-transparent rounded-full animate-spin mb-3" />
          <div className="text-slate-400 text-xs">Computing family tree layout...</div>
          <div className="text-slate-600 text-[10px] mt-1">{persons.length} members</div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 relative" style={{ backgroundColor: COLORS.BG_CANVAS }}>
      {/* Search bar */}
      <div className="absolute top-4 right-4 z-20">
        <SearchBar persons={persons} onSelectPerson={handleSearchSelect} />
      </div>

      {/* Generation layer labels - left side */}
      {showFilters && processedTree?.layers.map((layer) => {
        const layerNodes = nodes.filter((n) => n.type === "personNode" && layer.personIds.has(n.id));
        if (layerNodes.length === 0) return null;
        const avgY = layerNodes.reduce((sum, n) => sum + n.position.y, 0) / layerNodes.length;
        return (
          <div
            key={layer.level}
            className="absolute z-10 pointer-events-none select-none"
            style={{
              left: 8,
              top: avgY + 16,
              transform: "translateY(-50%)",
              transition: "top 0.3s ease",
            }}
          >
            <div className="text-[9px] font-medium tracking-wider uppercase" style={{ color: COLORS.GEN_LABEL, writingMode: "vertical-lr", textOrientation: "mixed" }}>
              {GEN_LABELS[layer.level] || `Gen ${layer.level}`}
            </div>
          </div>
        );
      })}

      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        defaultEdgeOptions={defaultEdgeOptions}
        onNodeClick={onNodeClick}
        onNodeMouseEnter={onNodeMouseEnter}
        onNodeMouseLeave={onNodeMouseLeave}
        fitView={false}
        minZoom={ZOOM.MIN}
        maxZoom={ZOOM.MAX}
        selectionMode={SelectionMode.Partial}
        panOnDrag={[0, 1, 2]}
        selectNodesOnDrag={false}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={true}
        className="bg-slate-900"
        style={{ width: "100%", height: "100%" }}
      >
        <Background variant={BackgroundVariant.Dots} gap={24} size={1.5} color="#334155" />
      </ReactFlow>

      {/* Generation layer toggle buttons */}
      <div className="absolute left-4 bottom-24 z-20 flex flex-col gap-1">
        {processedTree?.layers.map((layer) => (
          <button
            key={layer.level}
            onClick={() => toggleGeneration(layer.level)}
            className={`text-[8px] px-2 py-1 rounded transition-colors ${
              expandedGenerations.has(layer.level)
                ? "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                : "bg-slate-800 text-slate-500 border border-slate-700 hover:bg-slate-700"
            }`}
            title={`Toggle Gen ${layer.level}`}
          >
            {GEN_LABELS[layer.level]?.slice(0, 3) || `G${layer.level}`}
          </button>
        ))}
      </div>

      {/* Floating controls */}
      <ControlsPanel
        totalPersons={persons.length}
        totalMarriages={marriages.length}
        totalGenerations={processedTree?.layers.length ?? 0}
        onFitView={handleFitView}
        onCenterRoot={handleCenterRoot}
        focusMode={focusMode}
      />
    </div>
  );
}
