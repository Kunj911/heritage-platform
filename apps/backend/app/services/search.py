import uuid
import time
import math
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, desc, func

from app.core.config import settings
from app.models.auth import User
from app.models.registry import HeritageAsset, HeritageCategory, HeritageTag, Location, HistoricalPeriod
from app.models.family import FamilyRecipe, FamilyMigration, FamilyMember
from app.models.family_tree import Person
from app.services.viewer_relationships import ViewerRelationshipService
from app.models.search import (
    SearchIndex,
    SearchSyncJob,
    SearchQuery,
    SearchClick,
    SearchSuggestion
)
from app.repositories.search import SearchRepository, SearchAnalyticsRepository, SearchSyncRepository
from app.services.opensearch import OpenSearchClient

def check_user_role_level(user: Optional[User]) -> str:
    """
    Returns the role capability tier of the user:
    - 'admin_mod': Moderator, SiteAdministrator, PlatformAdministrator, SuperAdministrator
    - 'contributor': Contributor, Researcher
    - 'visitor': Guest, Visitor, or Anonymous (None)
    """
    if not user:
        return 'visitor'
    
    user_roles = [role.name for role in user.roles]
    admin_mod_roles = {"Moderator", "SiteAdministrator", "PlatformAdministrator", "SuperAdministrator"}
    contrib_roles = {"Contributor", "Researcher"}
    
    if any(role in admin_mod_roles for role in user_roles):
        return 'admin_mod'
    elif any(role in contrib_roles for role in user_roles):
        return 'contributor'
    return 'visitor'

class SearchAssetsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.opensearch_client = OpenSearchClient()
        self.analytics_repo = SearchAnalyticsRepository(db)
        self.search_repo = SearchRepository(db)

    async def search(
        self,
        query_text: Optional[str] = None,
        categories: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        heritage_type: Optional[str] = None,
        preservation_status: Optional[str] = None,
        historical_period: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius_km: Optional[float] = None,
        min_latitude: Optional[float] = None,
        max_latitude: Optional[float] = None,
        min_longitude: Optional[float] = None,
        max_longitude: Optional[float] = None,
        page: int = 1,
        size: int = 10,
        current_user: Optional[User] = None
    ) -> Dict[str, Any]:
        start_time = time.time()
        
        # Enforce page/size minimums
        page = max(1, page)
        size = max(1, min(100, size))
        offset = (page - 1) * size

        # Gather request filters for analytic log
        filters = {}
        if categories: filters["categories"] = categories
        if tags: filters["tags"] = tags
        if heritage_type: filters["heritage_type"] = heritage_type
        if preservation_status: filters["preservation_status"] = preservation_status
        if historical_period: filters["historical_period"] = historical_period
        if latitude is not None: filters["latitude"] = latitude
        if longitude is not None: filters["longitude"] = longitude
        if radius_km is not None: filters["radius_km"] = radius_km
        if min_latitude is not None: filters["min_latitude"] = min_latitude
        if max_latitude is not None: filters["max_latitude"] = max_latitude
        if min_longitude is not None: filters["min_longitude"] = min_longitude
        if max_longitude is not None: filters["max_longitude"] = max_longitude

        # Execute mock database query directly if in mock mode
        if self.opensearch_client.mock_mode:
            results_dict = await self._search_sqlite_fallback(
                query_text=query_text,
                categories=categories,
                tags=tags,
                heritage_type=heritage_type,
                preservation_status=preservation_status,
                historical_period=historical_period,
                latitude=latitude,
                longitude=longitude,
                radius_km=radius_km,
                min_latitude=min_latitude,
                max_latitude=max_latitude,
                min_longitude=min_longitude,
                max_longitude=max_longitude,
                offset=offset,
                limit=size,
                current_user=current_user
            )
        else:
            # Build and send search query to OpenSearch cluster
            results_dict = await self._search_opensearch(
                query_text=query_text,
                categories=categories,
                tags=tags,
                heritage_type=heritage_type,
                preservation_status=preservation_status,
                historical_period=historical_period,
                latitude=latitude,
                longitude=longitude,
                radius_km=radius_km,
                min_latitude=min_latitude,
                max_latitude=max_latitude,
                min_longitude=min_longitude,
                max_longitude=max_longitude,
                offset=offset,
                limit=size,
                current_user=current_user
            )

        duration_ms = int((time.time() - start_time) * 1000)

        # Log query analytics
        search_query_rec = SearchQuery(
            id=uuid.uuid4(),
            query_text=query_text or "",
            filters_json=filters,
            result_count=results_dict["total"],
            response_time_ms=duration_ms,
            user_id=current_user.id if current_user else None,
            created_at=datetime.now(timezone.utc)
        )
        await self.analytics_repo.create_query_record(search_query_rec)
        
        # Save search query ID inside response for click-tracking association
        results_dict["query_id"] = str(search_query_rec.id)
        results_dict["took_ms"] = duration_ms

        # Populate search suggestion if results are found
        if query_text and results_dict["total"] > 0:
            await self.search_repo.upsert_suggestion(query_text)

        await self.db.commit()
        return results_dict

    async def _search_sqlite_fallback(
        self,
        query_text: Optional[str],
        categories: Optional[List[str]],
        tags: Optional[List[str]],
        heritage_type: Optional[str],
        preservation_status: Optional[str],
        historical_period: Optional[str],
        latitude: Optional[float],
        longitude: Optional[float],
        radius_km: Optional[float],
        min_latitude: Optional[float],
        max_latitude: Optional[float],
        min_longitude: Optional[float],
        max_longitude: Optional[float],
        offset: int,
        limit: int,
        current_user: Optional[User]
    ) -> Dict[str, Any]:
        MAX_IN_MEMORY_SEARCH = 5000
        stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None))
        stmt = stmt.options(
            selectinload(HeritageAsset.category),
            selectinload(HeritageAsset.historical_period),
            selectinload(HeritageAsset.location),
            selectinload(HeritageAsset.tags)
        )

        # Apply RBAC restrictions
        role_tier = check_user_role_level(current_user)
        if role_tier == 'visitor':
            stmt = stmt.where(
                and_(
                    HeritageAsset.visibility_level == "public",
                    HeritageAsset.verification_status == "verified"
                )
            )
        elif role_tier == 'contributor':
            stmt = stmt.where(
                or_(
                    and_(
                        HeritageAsset.visibility_level == "public",
                        HeritageAsset.verification_status == "verified"
                    ),
                    and_(
                        HeritageAsset.visibility_level == "restricted",
                        HeritageAsset.created_by == current_user.email
                    )
                )
            )

        if categories:
            stmt = stmt.join(HeritageAsset.category).where(HeritageCategory.name.in_(categories))
        if historical_period:
            if not categories:
                stmt = stmt.join(HeritageAsset.historical_period)
            else:
                stmt = stmt.join(HeritageAsset.historical_period, isouter=True)
            stmt = stmt.where(HistoricalPeriod.name == historical_period)

        if heritage_type:
            stmt = stmt.where(HeritageAsset.heritage_type == heritage_type)
        if preservation_status:
            stmt = stmt.where(HeritageAsset.preservation_status == preservation_status)

        if min_latitude is not None and max_latitude is not None and min_longitude is not None and max_longitude is not None:
            stmt = stmt.join(HeritageAsset.location).where(
                and_(
                    Location.latitude >= min_latitude,
                    Location.latitude <= max_latitude,
                    Location.longitude >= min_longitude,
                    Location.longitude <= max_longitude
                )
            )

        has_post_filter = bool(tags) or (latitude is not None and radius_km is not None)

        if not has_post_filter:
            count_stmt = select(func.count()).select_from(stmt.subquery())
            count_res = await self.db.execute(count_stmt)
            total_count = count_res.scalar_one()

            stmt = stmt.offset(offset).limit(limit)
            exec_res = await self.db.execute(stmt)
            all_assets = list(exec_res.scalars().all())

            results = [self._format_asset_doc(a, 1.0) for a in all_assets]

            family_results = await self._search_family_items(query_text, limit, current_user)
            results.extend(family_results)
            total_count += len(family_results)

            facets = {}
            return {"total": total_count, "results": results, "facets": facets}

        stmt = stmt.limit(MAX_IN_MEMORY_SEARCH)
        exec_res = await self.db.execute(stmt)
        all_assets = list(exec_res.scalars().all())

        if tags:
            tag_set = {t.lower() for t in tags}
            all_assets = [
                a for a in all_assets if any(tag.name.lower() in tag_set for tag in a.tags)
            ]

        if latitude is not None and longitude is not None and radius_km is not None:
            filtered_by_radius = []
            for asset in all_assets:
                if asset.location and asset.location.latitude is not None and asset.location.longitude is not None:
                    dist = self._haversine(latitude, longitude, asset.location.latitude, asset.location.longitude)
                    if dist <= radius_km:
                        asset.temp_distance = dist
                        filtered_by_radius.append(asset)
            all_assets = filtered_by_radius

        scored_assets = []
        for asset in all_assets:
            score = 0.0
            if query_text:
                q = query_text.lower()
                if q in asset.title.lower():
                    score += 10.0
                if asset.summary and q in asset.summary.lower():
                    score += 5.0
                if asset.description and q in asset.description.lower():
                    score += 2.0
                if asset.category and q in asset.category.name.lower():
                    score += 3.0
                if any(q in tag.name.lower() for tag in asset.tags):
                    score += 4.0
                if score == 0.0:
                    continue
            if hasattr(asset, 'temp_distance'):
                score += (1000.0 - min(asset.temp_distance, 999.0)) / 100.0
            scored_assets.append((score, asset))

        scored_assets.sort(key=lambda x: (-x[0], x[1].title))
        total_count = len(scored_assets)
        paginated_pairs = scored_assets[offset : offset + limit]
        results = [self._format_asset_doc(asset, score) for score, asset in paginated_pairs]

        family_results = await self._search_family_items(query_text, limit, current_user)
        results.extend(family_results)
        total_count += len(family_results)

        facets = self._compute_facets(all_assets)

        return {"total": total_count, "results": results, "facets": facets}

    async def _search_opensearch(
        self,
        query_text: Optional[str],
        categories: Optional[List[str]],
        tags: Optional[List[str]],
        heritage_type: Optional[str],
        preservation_status: Optional[str],
        historical_period: Optional[str],
        latitude: Optional[float],
        longitude: Optional[float],
        radius_km: Optional[float],
        min_latitude: Optional[float],
        max_latitude: Optional[float],
        min_longitude: Optional[float],
        max_longitude: Optional[float],
        offset: int,
        limit: int,
        current_user: Optional[User]
    ) -> Dict[str, Any]:
        # Build OpenSearch DSL query
        must_queries = []
        filter_queries = []

        if query_text:
            must_queries.append({
                "multi_match": {
                    "query": query_text,
                    "fields": ["title^3.0", "tags^2.0", "summary^1.5", "description^1.0", "category^1.5", "historical_period^1.0"]
                }
            })
        else:
            must_queries.append({"match_all": {}})

        # Categories
        if categories:
            filter_queries.append({"terms": {"category.keyword": categories}})
        # Tags
        if tags:
            filter_queries.append({"terms": {"tags.keyword": tags}})
        # Heritage Type
        if heritage_type:
            filter_queries.append({"term": {"heritage_type.keyword": heritage_type}})
        # Preservation Status
        if preservation_status:
            filter_queries.append({"term": {"preservation_status.keyword": preservation_status}})
        # Historical Period
        if historical_period:
            filter_queries.append({"term": {"historical_period.keyword": historical_period}})

        # RBAC Filters
        role_tier = check_user_role_level(current_user)
        if role_tier == 'visitor':
            filter_queries.append({"term": {"visibility_level.keyword": "public"}})
            filter_queries.append({"term": {"verification_status.keyword": "verified"}})
        elif role_tier == 'contributor':
            filter_queries.append({
                "bool": {
                    "should": [
                        {
                            "bool": {
                                "must": [
                                    {"term": {"visibility_level.keyword": "public"}},
                                    {"term": {"verification_status.keyword": "verified"}}
                                ]
                            }
                        },
                        {
                            "bool": {
                                "must": [
                                    {"term": {"visibility_level.keyword": "restricted"}},
                                    {"term": {"created_by.keyword": current_user.email}}
                                ]
                            }
                        }
                    ],
                    "minimum_should_match": 1
                }
            })
        # Admin mod tier sees all indexed

        # Geo Filter
        if latitude is not None and longitude is not None and radius_km is not None:
            filter_queries.append({
                "geo_distance": {
                    "distance": f"{radius_km}km",
                    "location": {
                        "lat": latitude,
                        "lon": longitude
                    }
                }
            })
        elif min_latitude is not None and max_latitude is not None and min_longitude is not None and max_longitude is not None:
            filter_queries.append({
                "geo_bounding_box": {
                    "location": {
                        "top_left": {
                            "lat": max_latitude,
                            "lon": min_longitude
                        },
                        "bottom_right": {
                            "lat": min_latitude,
                            "lon": max_longitude
                        }
                    }
                }
            })

        body = {
            "from": offset,
            "size": limit,
            "query": {
                "bool": {
                    "must": must_queries,
                    "filter": filter_queries
                }
            },
            "aggs": {
                "heritage_types": {"terms": {"field": "heritage_type.keyword", "size": 10}},
                "preservation_statuses": {"terms": {"field": "preservation_status.keyword", "size": 10}},
                "categories": {"terms": {"field": "category.keyword", "size": 20}},
                "tags": {"terms": {"field": "tags.keyword", "size": 50}}
            }
        }

        # Sorting if geo coordinate is supplied
        if latitude is not None and longitude is not None:
            body["sort"] = [
                {
                    "_geo_distance": {
                        "location": {
                            "lat": latitude,
                            "lon": longitude
                        },
                        "order": "asc",
                        "unit": "km",
                        "distance_type": "arc"
                    }
                },
                "_score"
            ]

        # Call OpenSearch client search API
        raw_res = await self.opensearch_client.search(
            index_name=getattr(settings, "OPENSEARCH_INDEX_NAME", "heritage_assets"),
            body=body
        )

        # Extract values
        total_val = raw_res.get("hits", {}).get("total", {}).get("value", 0)
        hits = raw_res.get("hits", {}).get("hits", [])
        
        results = []
        for hit in hits:
            source = hit.get("_source", {})
            results.append({
                "id": hit.get("_id"),
                "score": hit.get("_score", 1.0),
                "title": source.get("title"),
                "slug": source.get("slug"),
                "summary": source.get("summary"),
                "heritage_type": source.get("heritage_type"),
                "preservation_status": source.get("preservation_status"),
                "category": source.get("category"),
                "tags": source.get("tags", []),
                "historical_period": source.get("historical_period"),
                "location": source.get("location"),
                "created_at": source.get("created_at")
            })

        # Process aggs into facets
        aggs = raw_res.get("aggregations", {})
        facets = {
            "heritage_type": {b["key"]: b["doc_count"] for b in aggs.get("heritage_types", {}).get("buckets", [])},
            "preservation_status": {b["key"]: b["doc_count"] for b in aggs.get("preservation_statuses", {}).get("buckets", [])},
            "category": {b["key"]: b["doc_count"] for b in aggs.get("categories", {}).get("buckets", [])},
            "tags": {b["key"]: b["doc_count"] for b in aggs.get("tags", {}).get("buckets", [])}
        }

        return {
            "total": total_val,
            "results": results,
            "facets": facets
        }

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Haversine formula to compute distance in kilometers between two coordinates."""
        R = 6371.0 # Earth radius in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c

    async def _search_family_items(
        self, query_text: Optional[str], limit: int, current_user: Optional[User] = None
    ) -> List[Dict[str, Any]]:
        if not query_text:
            return []
        q = query_text.lower()
        results: List[Dict[str, Any]] = []

        recipe_stmt = select(FamilyRecipe).where(
            or_(
                FamilyRecipe.title.ilike(f"%{q}%"),
                FamilyRecipe.description.ilike(f"%{q}%"),
            )
        ).limit(limit)
        recipe_res = await self.db.execute(recipe_stmt)
        for r in recipe_res.scalars().all():
            results.append({
                "id": str(r.id),
                "score": 5.0,
                "title": r.title,
                "type": "family_recipe",
                "summary": r.description,
                "family_id": str(r.family_id),
                "created_at": r.created_at.isoformat() if r.created_at else None
            })

        mig_stmt = select(FamilyMigration).where(
            or_(
                FamilyMigration.migration_title.ilike(f"%{q}%"),
                FamilyMigration.from_location.ilike(f"%{q}%"),
                FamilyMigration.to_location.ilike(f"%{q}%"),
                FamilyMigration.story.ilike(f"%{q}%"),
            )
        ).limit(limit)
        mig_res = await self.db.execute(mig_stmt)
        for m in mig_res.scalars().all():
            results.append({
                "id": str(m.id),
                "score": 5.0,
                "title": m.migration_title or f"{m.from_location} \u2192 {m.to_location}",
                "type": "family_migration",
                "summary": m.story,
                "from_location": m.from_location,
                "to_location": m.to_location,
                "family_id": str(m.family_id),
                "created_at": m.created_at.isoformat() if m.created_at else None
            })

        # Person search with relationship_to_viewer enrichment
        viewer_svc = ViewerRelationshipService(self.db) if current_user else None
        person_stmt = select(Person).where(
            or_(
                Person.first_name.ilike(f"%{q}%"),
                Person.middle_name.ilike(f"%{q}%"),
                Person.last_name.ilike(f"%{q}%"),
                Person.nickname.ilike(f"%{q}%"),
            )
        ).limit(limit)
        person_res = await self.db.execute(person_stmt)
        for p in person_res.scalars().all():
            rel = None
            if viewer_svc:
                viewer_p = await viewer_svc.resolve_viewer_person(current_user.id, p.family_id)
                if viewer_p and p.id != viewer_p.id:
                    r = await viewer_svc.get_relationship(viewer_p.id, p.id, p.family_id)
                    if r:
                        rel = r.get("relationship")
                elif viewer_p and p.id == viewer_p.id:
                    rel = "Self"
            full_name = " ".join(filter(None, [p.first_name, p.middle_name, p.last_name]))
            results.append({
                "id": str(p.id),
                "score": 6.0,
                "title": full_name,
                "type": "person",
                "summary": None,
                "family_id": str(p.family_id),
                "relationship_to_viewer": rel,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            })

        return results

    def _format_asset_doc(self, asset: HeritageAsset, score: float) -> Dict[str, Any]:
        """Converts database asset representation to expected search document dictionary."""
        return {
            "id": str(asset.id),
            "score": score,
            "title": asset.title,
            "slug": asset.slug,
            "summary": asset.summary,
            "heritage_type": asset.heritage_type,
            "preservation_status": asset.preservation_status,
            "category": asset.category.name if asset.category else None,
            "tags": [tag.name for tag in asset.tags],
            "historical_period": asset.historical_period.name if asset.historical_period else None,
            "location": {
                "lat": asset.location.latitude,
                "lon": asset.location.longitude
            } if asset.location and asset.location.latitude is not None else None,
            "created_at": asset.created_at.isoformat() if asset.created_at else None
        }

    def _compute_facets(self, assets: List[HeritageAsset]) -> Dict[str, Dict[str, int]]:
        """Aggregates attribute frequencies dynamically to construct facet dictionaries."""
        heritage_types = {}
        preservation_statuses = {}
        categories = {}
        tags = {}

        for a in assets:
            # type
            heritage_types[a.heritage_type] = heritage_types.get(a.heritage_type, 0) + 1
            # status
            preservation_statuses[a.preservation_status] = preservation_statuses.get(a.preservation_status, 0) + 1
            # category
            if a.category:
                categories[a.category.name] = categories.get(a.category.name, 0) + 1
            # tags
            for t in a.tags:
                tags[t.name] = tags.get(t.name, 0) + 1

        return {
            "heritage_type": heritage_types,
            "preservation_status": preservation_statuses,
            "category": categories,
            "tags": tags
        }


class AutocompleteService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = SearchRepository(db)

    async def get_suggestions(self, prefix: str, limit: int = 10) -> List[str]:
        if not prefix or len(prefix.strip()) < 2:
            return []
        
        recs = await self.repo.get_suggestions(prefix.strip(), limit)
        return [r.phrase for r in recs]


class RelatedContentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_related_assets(
        self,
        asset_id: uuid.UUID,
        limit: int = 5,
        current_user: Optional[User] = None
    ) -> List[Dict[str, Any]]:
        # Fetch the source asset
        stmt = select(HeritageAsset).where(
            and_(HeritageAsset.id == asset_id, HeritageAsset.deleted_at.is_(None))
        ).options(
            selectinload(HeritageAsset.category),
            selectinload(HeritageAsset.historical_period),
            selectinload(HeritageAsset.location),
            selectinload(HeritageAsset.tags)
        )
        res = await self.db.execute(stmt)
        source_asset = res.scalars().first()
        if not source_asset:
            return []

        # Find candidates (all active assets other than the source itself)
        cand_stmt = select(HeritageAsset).where(
            and_(HeritageAsset.id != asset_id, HeritageAsset.deleted_at.is_(None))
        ).options(
            selectinload(HeritageAsset.category),
            selectinload(HeritageAsset.historical_period),
            selectinload(HeritageAsset.location),
            selectinload(HeritageAsset.tags)
        )

        # Apply RBAC filters
        role_tier = check_user_role_level(current_user)
        if role_tier == 'visitor':
            cand_stmt = cand_stmt.where(
                and_(
                    HeritageAsset.visibility_level == "public",
                    HeritageAsset.verification_status == "verified"
                )
            )
        elif role_tier == 'contributor':
            cand_stmt = cand_stmt.where(
                or_(
                    and_(
                        HeritageAsset.visibility_level == "public",
                        HeritageAsset.verification_status == "verified"
                    ),
                    and_(
                        HeritageAsset.visibility_level == "restricted",
                        HeritageAsset.created_by == current_user.email
                    )
                )
            )

        cand_res = await self.db.execute(cand_stmt)
        candidates = cand_res.scalars().all()

        # Score matching factors: same category (+5), same period (+3), same tags (+2 per tag), close distance (<50km -> +4)
        scored_candidates = []
        source_tags = {t.name.lower() for t in source_asset.tags}

        for cand in candidates:
            score = 0.0
            
            # Same category
            if source_asset.category_id and cand.category_id == source_asset.category_id:
                score += 5.0
            
            # Same period
            if source_asset.historical_period_id and cand.historical_period_id == source_asset.historical_period_id:
                score += 3.0
            
            # Same tags
            cand_tags = {t.name.lower() for t in cand.tags}
            intersect = source_tags.intersection(cand_tags)
            score += len(intersect) * 2.0

            # Distance closeness
            if (source_asset.location and source_asset.location.latitude is not None and
                cand.location and cand.location.latitude is not None):
                dist = self._haversine(
                    source_asset.location.latitude,
                    source_asset.location.longitude,
                    cand.location.latitude,
                    cand.location.longitude
                )
                if dist <= 50.0:
                    score += 4.0

            if score > 0.0:
                scored_candidates.append((score, cand))

        # Sort by score descending and return top matches
        scored_candidates.sort(key=lambda x: (-x[0], x[1].title))
        
        results = []
        for score, cand in scored_candidates[:limit]:
            results.append({
                "id": str(cand.id),
                "title": cand.title,
                "slug": cand.slug,
                "summary": cand.summary,
                "heritage_type": cand.heritage_type,
                "score": score
            })
        return results

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c


class SearchAnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = SearchAnalyticsRepository(db)

    async def log_click(self, query_id: uuid.UUID, clicked_id: uuid.UUID, clicked_type: str, position: int) -> SearchClick:
        click = SearchClick(
            id=uuid.uuid4(),
            search_query_id=query_id,
            clicked_id=clicked_id,
            clicked_type=clicked_type,
            position=position,
            created_at=datetime.now(timezone.utc)
        )
        click = await self.repo.create_click_record(click)
        await self.db.commit()
        return click


class IndexSynchronizationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.opensearch_client = OpenSearchClient()
        self.sync_repo = SearchSyncRepository(db)

    async def sync_all(self) -> SearchSyncJob:
        # Create sync job record
        job = SearchSyncJob(
            id=uuid.uuid4(),
            job_type="reindex",
            status="running",
            records_processed=0,
            created_at=datetime.now(timezone.utc)
        )
        await self.sync_repo.create_sync_job(job)
        await self.db.commit()

        try:
            # Query all active assets to index
            stmt = select(HeritageAsset).where(HeritageAsset.deleted_at.is_(None)).options(
                selectinload(HeritageAsset.category),
                selectinload(HeritageAsset.historical_period),
                selectinload(HeritageAsset.location),
                selectinload(HeritageAsset.tags)
            )
            res = await self.db.execute(stmt)
            assets = res.scalars().all()

            docs = []
            for a in assets:
                docs.append({
                    "id": str(a.id),
                    "title": a.title,
                    "slug": a.slug,
                    "summary": a.summary,
                    "description": a.description,
                    "heritage_type": a.heritage_type,
                    "preservation_status": a.preservation_status,
                    "visibility_level": a.visibility_level,
                    "verification_status": a.verification_status,
                    "created_by": a.created_by,
                    "category": a.category.name if a.category else None,
                    "tags": [t.name for t in a.tags],
                    "historical_period": a.historical_period.name if a.historical_period else None,
                    "location": {
                        "lat": a.location.latitude,
                        "lon": a.location.longitude
                    } if a.location and a.location.latitude is not None else None,
                    "created_at": a.created_at.isoformat() if a.created_at else None
                })

            count = len(docs)
            if count > 0:
                await self.opensearch_client.bulk_index(
                    index_name=getattr(settings, "OPENSEARCH_INDEX_NAME", "heritage_assets"),
                    documents=docs
                )

            # Update job state
            job.status = "completed"
            job.records_processed = count
        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            
        job.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        return job

    async def sync_asset(self, asset_id: uuid.UUID) -> bool:
        # Fetch asset details
        stmt = select(HeritageAsset).where(
            and_(HeritageAsset.id == asset_id, HeritageAsset.deleted_at.is_(None))
        ).options(
            selectinload(HeritageAsset.category),
            selectinload(HeritageAsset.historical_period),
            selectinload(HeritageAsset.location),
            selectinload(HeritageAsset.tags)
        )
        res = await self.db.execute(stmt)
        asset = res.scalars().first()
        index_name = getattr(settings, "OPENSEARCH_INDEX_NAME", "heritage_assets")

        if not asset:
            # If asset not found or soft deleted, delete from OpenSearch index
            await self.opensearch_client.delete_document(index_name, str(asset_id))
            return True

        # Convert to indexing doc
        doc = {
            "title": asset.title,
            "slug": asset.slug,
            "summary": asset.summary,
            "description": asset.description,
            "heritage_type": asset.heritage_type,
            "preservation_status": asset.preservation_status,
            "visibility_level": asset.visibility_level,
            "verification_status": asset.verification_status,
            "created_by": asset.created_by,
            "category": asset.category.name if asset.category else None,
            "tags": [t.name for t in asset.tags],
            "historical_period": asset.historical_period.name if asset.historical_period else None,
            "location": {
                "lat": asset.location.latitude,
                "lon": asset.location.longitude
            } if asset.location and asset.location.latitude is not None else None,
            "created_at": asset.created_at.isoformat() if asset.created_at else None
        }

        # Index document in OpenSearch
        await self.opensearch_client.index_document(index_name, str(asset.id), doc)
        return True


# Worker function to execute background sync tasks seamlessly
async def sync_index_background(db: AsyncSession, asset_id: Optional[uuid.UUID] = None):
    sync_service = IndexSynchronizationService(db)
    if asset_id:
        await sync_service.sync_asset(asset_id)
    else:
        await sync_service.sync_all()
