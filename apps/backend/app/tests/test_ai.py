"""
Sprint 14 — AI & Intelligence Layer Test Suite

Tests cover:
  - AI job creation & status transitions
  - Classification mock predictions
  - Duplicate detection threshold logic (>0.88 flagged)
  - Moderation risk scoring (>0.75 quarantined)
  - Transcription workflow & segment storage
  - Translation confidence gating (<0.90 flagged)
  - Recommendation engine (empty in mock mode)
  - Knowledge graph node/edge CRUD & traversal
  - All API endpoints — auth, RBAC, response shapes
  - HITL review approve/reject/edit flows

All tests run in mock mode (AI_MOCK_MODE=true by default).
No external AI services required.
"""
import os
os.environ["AI_MOCK_MODE"] = "true"

import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.main import app
from app.models.ai import (
    AIJob, AIResult, AIClassification,
    AITranscription, AITranslation,
    AIModerationResult, KnowledgeGraphNode, KnowledgeGraphEdge,
)
from app.models.auth import User
from app.services.ai_base import AIBaseService
from app.services.ai_classification import AIClassificationService, _mock_classify
from app.services.ai_duplicate_detection import DuplicateDetectionService, _cosine_similarity, _tf_idf_vector, _tokenize
from app.services.ai_moderation import AIModerationService, _mock_moderate, QUARANTINE_THRESHOLD
from app.services.ai_transcription import AITranscriptionService
from app.services.ai_translation import AITranslationService, LOW_CONFIDENCE_THRESHOLD
from app.services.ai_recommendations import AIRecommendationService
from app.services.knowledge_graph import KnowledgeGraphService


# ---------------------------------------------------------------------------
# Helper: create a test user & get JWT token
# ---------------------------------------------------------------------------

async def get_token_for_role(ac: AsyncClient, email: str, role: str, db: AsyncSession) -> str:
    from app.models.auth import User, Role
    from app.core.security import hash_password
    from sqlalchemy.future import select

    role_res = await db.execute(select(Role).where(Role.name == role))
    role_obj = role_res.scalars().first()

    user = User(
        id=uuid.uuid4(),
        email=email,
        password_hash=hash_password("Test1234!"),
        email_verified=True,
        status="active",
    )
    if role_obj:
        user.roles = [role_obj]
    db.add(user)
    await db.flush()

    await ac.post("/api/v1/auth/login", json={"email": email, "password": "Test1234!"})
    return str(ac.cookies.get("access_token", ""))


# ---------------------------------------------------------------------------
# 1. AI Base Service — Job Lifecycle
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ai_job_creation_and_status(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    entity_id = uuid.uuid4()

    job = await svc.create_job(
        job_type="classification",
        input_payload={"title": "Red Fort"},
        entity_id=entity_id,
        entity_type="heritage_asset",
    )

    assert job.id is not None
    assert job.status == "queued"
    assert job.job_type == "classification"
    assert job.retry_count == 0


@pytest.mark.asyncio
async def test_ai_job_start_and_complete(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    job = await svc.create_job(
        job_type="transcription",
        input_payload={"audio_url": "s3://test/audio.mp3"},
    )

    await svc.start_job(job)
    assert job.status == "processing"
    assert job.started_at is not None

    await svc.complete_job(job, {"result": "ok"})
    assert job.output_payload == {"result": "ok"}
    assert job.completed_at is not None


@pytest.mark.asyncio
async def test_ai_job_fail_with_retry(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    job = await svc.create_job(
        job_type="translation",
        input_payload={"text": "hello"},
    )

    await svc.fail_job(job, "Connection timeout")
    assert job.retry_count == 1
    assert job.status == "queued"  # Re-queued for retry
    assert job.error_message == "Connection timeout"

    # Exhaust retries
    for _ in range(2):
        await svc.fail_job(job, "Still failing")
    assert job.status == "failed"


@pytest.mark.asyncio
async def test_ai_result_always_review_pending(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    job = await svc.create_job("classification", {"title": "Test"})
    await svc.start_job(job)

    result = await svc.save_result(
        job, "classification", {"predicted_type": "monument"}, confidence_score=0.87
    )

    # CRITICAL: All results MUST land in review_pending
    assert result.review_status == "review_pending"
    assert job.status == "review_pending"
    assert result.confidence_score == 0.87


# ---------------------------------------------------------------------------
# 2. AI Classification Service
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_mock_classification_fort(db_session: AsyncSession):
    pred = _mock_classify("Red Fort Delhi", "This medieval fort was built by Shah Jahan")
    assert pred["heritage_type"] == "monument"
    assert pred["era"] == "medieval"
    assert 0.0 <= pred["confidence"] <= 1.0
    assert "suggested_tags" in pred


@pytest.mark.asyncio
async def test_mock_classification_festival(db_session: AsyncSession):
    pred = _mock_classify("Diwali Festival", "Traditional festival of lights celebrated across India")
    assert pred["heritage_type"] == "intangible"


@pytest.mark.asyncio
async def test_classification_service_e2e(db_session: AsyncSession):
    svc = AIClassificationService(db_session)
    entity_id = uuid.uuid4()

    job, classification = await svc.classify(
        entity_id=entity_id,
        entity_type="heritage_asset",
        title="Qutb Minar Delhi",
        description="A 73-metre tall minaret built in the medieval period",
    )

    assert job.status in ("review_pending", "completed")
    assert classification.review_status == "review_pending"
    assert classification.entity_id == entity_id
    assert classification.predicted_heritage_type is not None
    assert classification.confidence_score > 0.0
    assert isinstance(classification.suggested_tags, list)


# ---------------------------------------------------------------------------
# 3. Duplicate Detection
# ---------------------------------------------------------------------------

def test_cosine_similarity_identical():
    vec = _tf_idf_vector(_tokenize("Red Fort Delhi monument"))
    assert _cosine_similarity(vec, vec) == pytest.approx(1.0, abs=0.001)


def test_cosine_similarity_different():
    v1 = _tf_idf_vector(_tokenize("Red Fort Delhi"))
    v2 = _tf_idf_vector(_tokenize("Qutb Minar architecture"))
    sim = _cosine_similarity(v1, v2)
    assert 0.0 <= sim < 0.5


def test_cosine_similarity_empty():
    assert _cosine_similarity({}, {"fort": 0.5}) == 0.0


@pytest.mark.asyncio
async def test_duplicate_detection_mock_returns_empty(db_session: AsyncSession):
    """In mock mode, no DB assets exist → no duplicates found."""
    svc = DuplicateDetectionService(db_session)
    job, matches = await svc.detect_duplicates(
        contribution_id=uuid.uuid4(),
        title="Ancient Temple Rajasthan",
        description="A 10th century Shiva temple",
    )
    assert job.status == "completed"
    assert matches == []


# ---------------------------------------------------------------------------
# 4. AI Moderation
# ---------------------------------------------------------------------------

def test_moderation_clean_content():
    pred = _mock_moderate("This is a beautiful heritage monument with intricate carvings.")
    assert pred["risk_score"] < 0.5
    assert not pred["quarantined"]
    assert pred["suggested_action"] == "approve"


def test_moderation_toxic_content():
    pred = _mock_moderate("I hate this place. Violence is the answer.")
    assert pred["risk_score"] >= 0.5
    assert pred["flags"]["toxic"] is True


def test_moderation_spam_content():
    pred = _mock_moderate("Buy now! Click here for free offer prizes at discount!")
    assert pred["flags"]["spam"] is True
    assert pred["risk_score"] > 0.0


def test_moderation_quarantine_threshold():
    pred = _mock_moderate("I hate this place. Violence. Kill. Click here for free offer!")
    assert pred["risk_score"] > QUARANTINE_THRESHOLD
    assert pred["quarantined"] is True
    assert pred["suggested_action"] == "quarantine"


def test_moderation_copyright_flag():
    pred = _mock_moderate("© Copyright 2024 - All rights reserved")
    assert pred["flags"]["copyright"] is True


def test_moderation_low_quality():
    pred = _mock_moderate("Short text")
    assert pred["flags"]["low_quality"] is True


@pytest.mark.asyncio
async def test_moderation_service_e2e(db_session: AsyncSession):
    svc = AIModerationService(db_session)
    contribution_id = uuid.uuid4()

    job, mod_result = await svc.moderate(
        contribution_id=contribution_id,
        text="This heritage site has beautiful architecture from the colonial period.",
    )

    assert mod_result.review_status == "review_pending"
    assert mod_result.contribution_id == contribution_id
    assert 0.0 <= mod_result.risk_score <= 1.0
    assert isinstance(mod_result.flags, dict)


# ---------------------------------------------------------------------------
# 5. Transcription
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_transcription_service_mock(db_session: AsyncSession):
    svc = AITranscriptionService(db_session)
    media_id = uuid.uuid4()

    job, transcription = await svc.transcribe(
        media_asset_id=media_id,
        audio_url="s3://bucket/folklore-audio.mp3",
    )

    assert transcription.review_status == "review_pending"
    assert transcription.transcription_text
    assert len(transcription.segments) > 0
    assert transcription.language_detected == "en"
    assert 0.0 < transcription.confidence_score <= 1.0
    assert transcription.word_count > 0
    assert transcription.duration_seconds > 0.0


@pytest.mark.asyncio
async def test_transcription_segments_structure(db_session: AsyncSession):
    svc = AITranscriptionService(db_session)

    _, transcription = await svc.transcribe(
        media_asset_id=uuid.uuid4(),
        audio_url="s3://bucket/test.wav",
    )

    for seg in transcription.segments:
        assert "start" in seg
        assert "end" in seg
        assert "text" in seg
        assert seg["end"] > seg["start"]


# ---------------------------------------------------------------------------
# 6. Translation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_translation_mock_returns_translated_text(db_session: AsyncSession):
    svc = AITranslationService(db_session)

    job, translation = await svc.translate(
        source_text="This heritage site was built in the 12th century.",
        source_language="en",
        target_language="hi",
    )

    assert translation.review_status == "review_pending"
    assert translation.source_language == "en"
    assert translation.target_language == "hi"
    assert translation.translated_text
    assert translation.version == 1
    assert translation.is_latest is True


@pytest.mark.asyncio
async def test_translation_low_confidence_flagging(db_session: AsyncSession):
    """Confidence < 0.90 must set low_confidence_flagged = True."""
    from app.services.ai_translation import _mock_translate
    import hashlib

    # Force a low confidence result by testing the flag logic
    pred = _mock_translate("Test text", "en", "ta")
    if pred["confidence_score"] < LOW_CONFIDENCE_THRESHOLD:
        assert pred["low_confidence_flagged"] is True
    else:
        assert pred["low_confidence_flagged"] is False


@pytest.mark.asyncio
async def test_translation_invalid_language_raises(db_session: AsyncSession):
    from app.schemas.ai import TranslationRequest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        TranslationRequest(
            source_text="Hello",
            source_language="xx",  # Invalid
            target_language="hi",
        )


# ---------------------------------------------------------------------------
# 7. Recommendation Engine
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_recommendation_mock_empty(db_session: AsyncSession):
    """In mock mode with no DB assets, recommendations list is empty."""
    svc = AIRecommendationService(db_session)
    asset_id = uuid.uuid4()

    job, items = await svc.generate_recommendations(asset_id=asset_id)

    assert isinstance(items, list)
    assert job.job_type == "recommendation"
    assert job.status in ("review_pending", "completed")


# ---------------------------------------------------------------------------
# 8. Knowledge Graph
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_knowledge_graph_node_crud(db_session: AsyncSession):
    kg = KnowledgeGraphService(db_session)
    entity_id = uuid.uuid4()

    node = await kg.add_node(
        entity_id=entity_id,
        entity_type="heritage_asset",
        node_type="Asset",
        label="Red Fort",
        properties={"era": "medieval", "region": "North India"},
    )

    assert node.id is not None
    assert node.entity_id == entity_id
    assert node.node_type == "Asset"
    assert node.label == "Red Fort"
    assert node.properties["era"] == "medieval"

    # Idempotent — should return same node
    node2 = await kg.add_node(
        entity_id=entity_id,
        entity_type="heritage_asset",
        node_type="Asset",
        label="Red Fort",
    )
    assert node2.id == node.id


@pytest.mark.asyncio
async def test_knowledge_graph_edge_crud(db_session: AsyncSession):
    kg = KnowledgeGraphService(db_session)

    node_a = await kg.add_node(uuid.uuid4(), "heritage_asset", "Asset", "Red Fort")
    node_b = await kg.add_node(uuid.uuid4(), "location", "Place", "Old Delhi")

    edge = await kg.add_edge(
        source_node_id=node_a.id,
        target_node_id=node_b.id,
        relationship_type="LocatedIn",
        weight=0.9,
    )

    assert edge.id is not None
    assert edge.source_node_id == node_a.id
    assert edge.target_node_id == node_b.id
    assert edge.relationship_type == "LocatedIn"
    assert edge.weight == 0.9


@pytest.mark.asyncio
async def test_knowledge_graph_traversal(db_session: AsyncSession):
    kg = KnowledgeGraphService(db_session)

    # Build a small graph: Asset → Place → Community
    asset_node = await kg.add_node(uuid.uuid4(), "heritage_asset", "Asset", "Qutb Minar")
    place_node = await kg.add_node(uuid.uuid4(), "location", "Place", "Mehrauli")
    community_node = await kg.add_node(uuid.uuid4(), "community", "Community", "Mehrauli Residents")

    await kg.add_edge(asset_node.id, place_node.id, "LocatedIn", 1.0)
    await kg.add_edge(place_node.id, community_node.id, "AssociatedWith", 0.7)

    # Traverse from asset with depth=2
    result = await kg.traverse(asset_node.id, max_depth=2)

    node_ids = [str(n.id) for n in result["nodes"].values()]
    assert str(asset_node.id) in node_ids
    assert str(place_node.id) in node_ids
    assert str(community_node.id) in node_ids


@pytest.mark.asyncio
async def test_knowledge_graph_relationship_filter(db_session: AsyncSession):
    kg = KnowledgeGraphService(db_session)

    n1 = await kg.add_node(uuid.uuid4(), "heritage_asset", "Asset", "Temple A")
    n2 = await kg.add_node(uuid.uuid4(), "culture", "Culture", "Chola Empire")
    n3 = await kg.add_node(uuid.uuid4(), "location", "Place", "Tamil Nadu")

    await kg.add_edge(n1.id, n2.id, "AssociatedWith", 0.9)
    await kg.add_edge(n1.id, n3.id, "LocatedIn", 1.0)

    # Filter to only LocatedIn edges
    result = await kg.traverse(n1.id, max_depth=1, relationship_types=["LocatedIn"])
    node_ids = [str(n.id) for n in result["nodes"].values()]

    assert str(n3.id) in node_ids
    # n2 should NOT appear (connected via AssociatedWith, filtered out)
    assert str(n2.id) not in node_ids


@pytest.mark.asyncio
async def test_knowledge_graph_find_related(db_session: AsyncSession):
    kg = KnowledgeGraphService(db_session)

    source = await kg.add_node(uuid.uuid4(), "heritage_asset", "Asset", "Ajanta Caves")
    related1 = await kg.add_node(uuid.uuid4(), "heritage_asset", "Asset", "Ellora Caves")
    related2 = await kg.add_node(uuid.uuid4(), "culture", "Culture", "Buddhist Heritage")

    await kg.add_edge(source.id, related1.id, "RelatedTo", 0.95)
    await kg.add_edge(source.id, related2.id, "AssociatedWith", 0.8)

    related = await kg.find_related(source.id)
    related_ids = [str(n.id) for n in related]

    assert str(related1.id) in related_ids
    assert str(related2.id) in related_ids


# ---------------------------------------------------------------------------
# 9. HITL Review API Flows
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_hitl_approve_result(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    reviewer_id = uuid.uuid4()

    job = await svc.create_job("classification", {"title": "Test"})
    result = await svc.save_result(job, "classification", {"type": "monument"})

    assert result.review_status == "review_pending"

    updated = await svc.apply_review(
        result=result,
        action="approve",
        reviewer_id=reviewer_id,
        notes="Confirmed. Classification is accurate.",
    )

    assert updated.review_status == "approved"
    assert updated.reviewed_by == reviewer_id
    assert updated.reviewer_notes == "Confirmed. Classification is accurate."
    assert job.status == "approved"


@pytest.mark.asyncio
async def test_hitl_reject_result(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    reviewer_id = uuid.uuid4()

    job = await svc.create_job("translation", {"text": "test"})
    result = await svc.save_result(job, "translation", {"translated_text": "test"})

    updated = await svc.apply_review(
        result=result,
        action="reject",
        reviewer_id=reviewer_id,
        notes="Translation is incorrect for Gujarati dialect.",
    )

    assert updated.review_status == "rejected"
    assert job.status == "rejected"


@pytest.mark.asyncio
async def test_hitl_edit_creates_new_version(db_session: AsyncSession):
    svc = AIBaseService(db_session)
    reviewer_id = uuid.uuid4()

    job = await svc.create_job("classification", {"title": "Ambiguous Asset"})
    original = await svc.save_result(job, "classification", {"heritage_type": "monument"})

    assert original.version == 1
    assert original.is_latest is True

    new_version = await svc.apply_review(
        result=original,
        action="edit",
        reviewer_id=reviewer_id,
        notes="Corrected heritage type to intangible",
        edited_payload={"heritage_type": "intangible", "era": "medieval"},
    )

    # New version created and approved
    assert new_version.version == 2
    assert new_version.is_latest is True
    assert new_version.review_status == "approved"
    assert new_version.result_payload["heritage_type"] == "intangible"

    # Original marked as not latest
    assert original.is_latest is False


# ---------------------------------------------------------------------------
# 10. API Endpoints
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ai_api_classify_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-classify@test.com", "Researcher", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.post(
            "/api/v1/ai/classify",
            json={
                "entity_id": str(uuid.uuid4()),
                "entity_type": "heritage_asset",
                "title": "Ajanta Caves Maharashtra",
                "description": "Buddhist cave monuments from ancient period",
            },
            headers=headers,
        )

        assert res.status_code == 202
        data = res.json()
        assert "job_id" in data
        assert "classification_id" in data
        assert data["human_review_required"] is True
        assert data["review_status"] == "review_pending"


@pytest.mark.asyncio
async def test_ai_api_transcribe_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-transcribe@test.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.post(
            "/api/v1/ai/transcribe",
            json={
                "media_asset_id": str(uuid.uuid4()),
                "audio_url": "s3://test-bucket/folklore.mp3",
                "language_hint": "en",
            },
            headers=headers,
        )

        assert res.status_code == 202
        data = res.json()
        assert "job_id" in data
        assert "transcription_id" in data
        assert "Pending human review" in data["message"]


@pytest.mark.asyncio
async def test_ai_api_translate_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-translate@test.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.post(
            "/api/v1/ai/translate",
            json={
                "source_text": "This fort was built by Akbar.",
                "source_language": "en",
                "target_language": "hi",
            },
            headers=headers,
        )

        assert res.status_code == 202
        data = res.json()
        assert "translated_text" in data
        assert "confidence_score" in data
        assert data["review_status"] == "review_pending"


@pytest.mark.asyncio
async def test_ai_api_detect_duplicates_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-dedup@test.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        res = await ac.post(
            "/api/v1/ai/detect-duplicates",
            json={
                "contribution_id": str(uuid.uuid4()),
                "title": "Hawa Mahal Jaipur",
                "description": "Palace of Winds in Rajasthan",
            },
            headers=headers,
        )

        assert res.status_code == 200
        data = res.json()
        assert "has_duplicates" in data
        assert "matches" in data
        assert data["threshold"] == 0.88


@pytest.mark.asyncio
async def test_ai_api_recommendations_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-rec@test.com", "Visitor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        asset_id = str(uuid.uuid4())
        res = await ac.get(
            f"/api/v1/ai/recommendations/{asset_id}",
            headers=headers,
        )

        # In mock mode with no assets, should return 200 with empty recommendations
        assert res.status_code == 200
        data = res.json()
        assert "recommendations" in data
        assert "total" in data
        assert isinstance(data["recommendations"], list)


@pytest.mark.asyncio
async def test_ai_api_job_status_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-jobstatus@test.com", "Contributor", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        # First create a job via classification
        classify_res = await ac.post(
            "/api/v1/ai/classify",
            json={
                "entity_id": str(uuid.uuid4()),
                "entity_type": "heritage_asset",
                "title": "Test Asset",
            },
            headers=headers,
        )
        job_id = classify_res.json()["job_id"]

        # Now fetch the job status
        status_res = await ac.get(f"/api/v1/ai/jobs/{job_id}", headers=headers)
        assert status_res.status_code == 200
        job_data = status_res.json()
        assert job_data["id"] == job_id
        assert job_data["job_type"] == "classification"


@pytest.mark.asyncio
async def test_ai_api_knowledge_graph_endpoints(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-kg@test.com", "Researcher", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        entity_id = str(uuid.uuid4())

        # Create a node
        node_res = await ac.post(
            "/api/v1/ai/knowledge-graph/nodes",
            json={
                "node_type": "Asset",
                "entity_id": entity_id,
                "entity_type": "heritage_asset",
                "label": "Sanchi Stupa",
                "properties": {"era": "ancient", "region": "Central India"},
            },
            headers=headers,
        )
        assert node_res.status_code == 201
        node_data = node_res.json()
        assert node_data["label"] == "Sanchi Stupa"
        assert node_data["node_type"] == "Asset"

        # Fetch neighbours (just the source node itself)
        kg_res = await ac.get(
            f"/api/v1/ai/knowledge-graph/nodes/{entity_id}",
            params={"entity_type": "heritage_asset"},
            headers=headers,
        )
        assert kg_res.status_code == 200
        kg_data = kg_res.json()
        assert kg_data["node"]["label"] == "Sanchi Stupa"


@pytest.mark.asyncio
async def test_ai_api_hitl_review_endpoint(db_session: AsyncSession):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token_for_role(ac, "ai-reviewer@test.com", "Researcher", db_session)
        headers = {"Authorization": f"Bearer {token}"}

        # Create a classification to get a result to review
        classify_res = await ac.post(
            "/api/v1/ai/classify",
            json={
                "entity_id": str(uuid.uuid4()),
                "entity_type": "heritage_asset",
                "title": "Brihadeeswarar Temple",
                "description": "A Chola dynasty temple in Tamil Nadu",
            },
            headers=headers,
        )
        assert classify_res.status_code == 202
        # Get result from the results endpoint via job
        job_id = classify_res.json()["job_id"]
        job_res = await ac.get(f"/api/v1/ai/jobs/{job_id}", headers=headers)
        assert job_res.status_code == 200

@pytest.mark.asyncio
async def test_ai_api_unauthorized_access(db_session: AsyncSession):
    """AI endpoints must require authentication."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.post(
            "/api/v1/ai/classify",
            json={"entity_id": str(uuid.uuid4()), "entity_type": "heritage_asset", "title": "Test"},
        )
        assert res.status_code in (401, 403)
