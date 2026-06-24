"""
Knowledge Graph Service

Manages nodes and edges for the Heritage Knowledge Graph.

Node Types: Asset | Place | Culture | Community | Era | Tradition
Edge Types: LocatedIn | AssociatedWith | CustomOf | RelatedTo | PartOf

Used by:
  - Recommendation Engine (graph boost)
  - Semantic Enrichment (suggested connections)
  - Public exploration view
"""
import uuid
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.ai import KnowledgeGraphNode, KnowledgeGraphEdge

VALID_NODE_TYPES = {"Asset", "Place", "Culture", "Community", "Era", "Tradition"}
VALID_RELATIONSHIP_TYPES = {"LocatedIn", "AssociatedWith", "CustomOf", "RelatedTo", "PartOf"}


class KnowledgeGraphService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ------------------------------------------------------------------
    # Node Management
    # ------------------------------------------------------------------

    async def add_node(
        self,
        entity_id: uuid.UUID,
        entity_type: str,
        node_type: str,
        label: str,
        properties: Optional[dict[str, Any]] = None,
        created_by: Optional[str] = None,
    ) -> KnowledgeGraphNode:
        """Insert a new knowledge graph node. Idempotent — skip if already exists."""
        existing = await self.db.execute(
            select(KnowledgeGraphNode).where(
                KnowledgeGraphNode.entity_id == entity_id,
                KnowledgeGraphNode.entity_type == entity_type,
                KnowledgeGraphNode.deleted_at.is_(None),
            )
        )
        node = existing.scalars().first()
        if node:
            return node

        node = KnowledgeGraphNode(
            id=uuid.uuid4(),
            node_type=node_type,
            entity_id=entity_id,
            entity_type=entity_type,
            label=label,
            properties=properties or {},
            created_by=created_by,
        )
        self.db.add(node)
        await self.db.flush()
        return node

    async def get_node(self, node_id: uuid.UUID) -> Optional[KnowledgeGraphNode]:
        result = await self.db.execute(
            select(KnowledgeGraphNode).where(
                KnowledgeGraphNode.id == node_id,
                KnowledgeGraphNode.deleted_at.is_(None),
            )
        )
        return result.scalars().first()

    async def get_node_by_entity(
        self, entity_id: uuid.UUID, entity_type: str
    ) -> Optional[KnowledgeGraphNode]:
        result = await self.db.execute(
            select(KnowledgeGraphNode).where(
                KnowledgeGraphNode.entity_id == entity_id,
                KnowledgeGraphNode.entity_type == entity_type,
                KnowledgeGraphNode.deleted_at.is_(None),
            )
        )
        return result.scalars().first()

    async def delete_node(self, node_id: uuid.UUID) -> bool:
        from datetime import datetime, timezone
        result = await self.db.execute(
            select(KnowledgeGraphNode).where(KnowledgeGraphNode.id == node_id)
        )
        node = result.scalars().first()
        if not node:
            return False
        node.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True

    # ------------------------------------------------------------------
    # Edge Management
    # ------------------------------------------------------------------

    async def add_edge(
        self,
        source_node_id: uuid.UUID,
        target_node_id: uuid.UUID,
        relationship_type: str,
        weight: float = 1.0,
        properties: Optional[dict[str, Any]] = None,
        created_by: Optional[str] = None,
    ) -> KnowledgeGraphEdge:
        """Add a directed edge. Idempotent — returns existing if already present."""
        existing = await self.db.execute(
            select(KnowledgeGraphEdge).where(
                KnowledgeGraphEdge.source_node_id == source_node_id,
                KnowledgeGraphEdge.target_node_id == target_node_id,
                KnowledgeGraphEdge.relationship_type == relationship_type,
                KnowledgeGraphEdge.deleted_at.is_(None),
            )
        )
        edge = existing.scalars().first()
        if edge:
            return edge

        edge = KnowledgeGraphEdge(
            id=uuid.uuid4(),
            source_node_id=source_node_id,
            target_node_id=target_node_id,
            relationship_type=relationship_type,
            weight=weight,
            properties=properties or {},
            created_by=created_by,
        )
        self.db.add(edge)
        await self.db.flush()
        return edge

    async def get_outgoing_edges(self, node_id: uuid.UUID) -> list[KnowledgeGraphEdge]:
        result = await self.db.execute(
            select(KnowledgeGraphEdge).where(
                KnowledgeGraphEdge.source_node_id == node_id,
                KnowledgeGraphEdge.deleted_at.is_(None),
            )
        )
        return result.scalars().all()

    async def get_incoming_edges(self, node_id: uuid.UUID) -> list[KnowledgeGraphEdge]:
        result = await self.db.execute(
            select(KnowledgeGraphEdge).where(
                KnowledgeGraphEdge.target_node_id == node_id,
                KnowledgeGraphEdge.deleted_at.is_(None),
            )
        )
        return result.scalars().all()

    # ------------------------------------------------------------------
    # Graph Traversal
    # ------------------------------------------------------------------

    async def traverse(
        self,
        node_id: uuid.UUID,
        max_depth: int = 2,
        relationship_types: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """
        BFS traversal up to max_depth hops.
        Returns dict with visited node IDs and their edges.
        """
        visited_nodes: dict[str, KnowledgeGraphNode] = {}
        visited_edges: list[KnowledgeGraphEdge] = []
        queue: list[tuple[uuid.UUID, int]] = [(node_id, 0)]
        seen: set[str] = set()

        while queue:
            current_id, depth = queue.pop(0)
            current_key = str(current_id)

            if current_key in seen or depth > max_depth:
                continue
            seen.add(current_key)

            node = await self.get_node(current_id)
            if node:
                visited_nodes[current_key] = node

            # Get outgoing edges
            edges_q = select(KnowledgeGraphEdge).where(
                KnowledgeGraphEdge.source_node_id == current_id,
                KnowledgeGraphEdge.deleted_at.is_(None),
            )
            if relationship_types:
                edges_q = edges_q.where(
                    KnowledgeGraphEdge.relationship_type.in_(relationship_types)
                )
            edge_result = await self.db.execute(edges_q)
            edges = edge_result.scalars().all()

            for edge in edges:
                visited_edges.append(edge)
                target_key = str(edge.target_node_id)
                if target_key not in seen and depth < max_depth:
                    queue.append((edge.target_node_id, depth + 1))

        return {
            "nodes": visited_nodes,
            "edges": visited_edges,
        }

    async def find_related(
        self,
        node_id: uuid.UUID,
        relationship_types: Optional[list[str]] = None,
    ) -> list[KnowledgeGraphNode]:
        """Find directly connected neighbours (depth=1)."""
        traversal = await self.traverse(node_id, max_depth=1, relationship_types=relationship_types)
        return [n for k, n in traversal["nodes"].items() if str(n.id) != str(node_id)]

    async def get_neighbours_response(self, node_id: uuid.UUID) -> dict[str, Any]:
        """Full neighbour payload for the API response."""
        node = await self.get_node(node_id)
        if not node:
            return {}
        outgoing = await self.get_outgoing_edges(node_id)
        neighbour_ids = [e.target_node_id for e in outgoing]
        neighbours = []
        for nid in neighbour_ids:
            n = await self.get_node(nid)
            if n:
                neighbours.append(n)
        return {"node": node, "edges": outgoing, "neighbours": neighbours}
