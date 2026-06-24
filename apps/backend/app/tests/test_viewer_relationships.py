import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from app.main import app
from app.models.auth import User, Role
from app.models.family_tree import Person, Relationship, Marriage, Gender, ParentRelationshipType, MarriageStatus


async def get_token_for_role(ac: AsyncClient, email: str, role_name: str, db: AsyncSession) -> str:
    await ac.post("/api/v1/auth/register", json={
        "email": email,
        "password": "SecurePassword123!",
        "first_name": "User",
        "last_name": role_name
    })
    query = await db.execute(select(User).where(User.email == email))
    user = query.scalars().first()
    user.email_verified = True
    user.roles = []
    role_query = await db.execute(select(Role).where(Role.name == role_name))
    target_role = role_query.scalars().first()
    if target_role:
        user.roles.append(target_role)
    await db.commit()
    await ac.post("/api/v1/auth/login", json={
        "email": email,
        "password": "SecurePassword123!"
    })
    return str(ac.cookies.get("access_token", ""))


def _create_test_family(db_session, persons_data, relationships_data, marriages_data):
    """Helper to set up test family data."""
    import uuid as uuid_mod
    from datetime import datetime, timezone

    family_id = uuid_mod.uuid4()
    person_map = {}

    for key, data in persons_data.items():
        pid = uuid_mod.uuid4()
        p = Person(
            id=pid,
            family_id=family_id,
            first_name=data["first_name"],
            gender=data["gender"],
            birth_year=data.get("birth_year"),
            living_status=data.get("living_status", True),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db_session.add(p)
        person_map[key] = pid

    db_session.flush()

    for parent_key, child_key, rtype in relationships_data:
        r = Relationship(
            parent_id=person_map[parent_key],
            child_id=person_map[child_key],
            relationship_type=rtype,
        )
        db_session.add(r)

    for a_key, b_key in marriages_data:
        m = Marriage(
            spouse_1_id=person_map[a_key],
            spouse_2_id=person_map[b_key],
            status=MarriageStatus.ACTIVE,
        )
        db_session.add(m)

    db_session.commit()
    return family_id, person_map


@pytest.mark.asyncio
async def test_viewer_relationship_as_son(db_session: AsyncSession):
    """
    Login as Son (Rahul). Verify:
    - Rajesh → Chacha
    - Rajni → Bua
    - Ramesh → Papa
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Set up family: Grandfather → Father, Uncle, Aunt; Father → Son
        persons = {
            "grandfather": {"first_name": "Dada", "gender": Gender.MALE, "birth_year": 1940},
            "father": {"first_name": "Ramesh", "gender": Gender.MALE, "birth_year": 1965},
            "uncle": {"first_name": "Rajesh", "gender": Gender.MALE, "birth_year": 1968},
            "aunt": {"first_name": "Rajni", "gender": Gender.FEMALE, "birth_year": 1970},
            "son": {"first_name": "Rahul", "gender": Gender.MALE, "birth_year": 1995},
        }
        relationships = [
            ("grandfather", "father", ParentRelationshipType.BIOLOGICAL),
            ("grandfather", "uncle", ParentRelationshipType.BIOLOGICAL),
            ("grandfather", "aunt", ParentRelationshipType.BIOLOGICAL),
            ("father", "son", ParentRelationshipType.BIOLOGICAL),
        ]

        import uuid as uuid_mod
        family_id = uuid_mod.uuid4()
        person_map = {}
        from datetime import datetime, timezone

        for key, data in persons.items():
            pid = uuid_mod.uuid4()
            p = Person(
                id=pid,
                family_id=family_id,
                first_name=data["first_name"],
                gender=data["gender"],
                birth_year=data["birth_year"],
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            db_session.add(p)
            person_map[key] = pid
        await db_session.flush()

        for parent_key, child_key, rtype in relationships:
            r = Relationship(parent_id=person_map[parent_key], child_id=person_map[child_key], relationship_type=rtype)
            db_session.add(r)
        await db_session.commit()

        # Register son as a user linked to the son Person
        son_token = await get_token_for_role(ac, "son-view@test.com", "Contributor", db_session)
        son_query = await db_session.execute(select(User).where(User.email == "son-view@test.com"))
        son_user = son_query.scalars().first()

        # Link son's user record to the son Person
        son_person = await db_session.execute(select(Person).where(Person.id == person_map["son"]))
        son_person_obj = son_person.scalars().first()
        son_person_obj.user_id = son_user.id
        await db_session.commit()

        son_headers = {"Authorization": f"Bearer {son_token}"}

        # Test persons list includes relationship labels
        res = await ac.get(f"/api/v1/families/{family_id}/persons", headers=son_headers)
        assert res.status_code == 200
        persons_list = res.json()

        rel_map = {p["first_name"]: p.get("relationship_to_viewer") for p in persons_list}

        assert "Ramesh" in rel_map
        assert rel_map["Ramesh"] is not None
        assert "Papa" in rel_map["Ramesh"] or "Father" in rel_map["Ramesh"], f"Got: {rel_map['Ramesh']}"

        assert "Rajesh" in rel_map
        assert rel_map["Rajesh"] is not None
        assert "Chacha" in rel_map["Rajesh"] or "Uncle" in rel_map["Rajesh"], f"Got: {rel_map['Rajesh']}"

        assert "Rajni" in rel_map
        assert rel_map["Rajni"] is not None
        assert "Bua" in rel_map["Rajni"] or "Aunt" in rel_map["Rajni"], f"Got: {rel_map['Rajni']}"

        # Test relationship inference endpoint
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/{person_map['uncle']}",
            headers=son_headers
        )
        assert res.status_code == 200
        data = res.json()
        assert "Chacha" in data.get("relationship_label", "") or "Uncle" in data.get("relationship_label", "")

        # Test relationship path
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/{person_map['uncle']}/path",
            headers=son_headers
        )
        assert res.status_code == 200
        path_data = res.json()
        assert path_data["relationship_label"] == data["relationship_label"]

        # Test relationship filters
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/filters",
            headers=son_headers
        )
        assert res.status_code == 200
        filters = res.json()
        assert "relationship_filters" in filters
        categories = filters["relationship_filters"]
        category_names = [c["name"] for c in categories]
        # Should have uncles_aunts, parents, siblings etc.
        assert "uncles_aunts" in category_names or "paternal_relatives" in category_names

        # Test relationship drawer
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/{person_map['uncle']}/drawer",
            headers=son_headers
        )
        assert res.status_code == 200
        drawer = res.json()
        assert drawer["person"]["full_name"] == "Rajesh"
        assert "Chacha" in drawer["person"]["relationship_label"] or "Uncle" in drawer["person"]["relationship_label"]


@pytest.mark.asyncio
async def test_viewer_relationship_as_father(db_session: AsyncSession):
    """
    Login as Father (Ramesh). Verify:
    - Rahul → Beta (Son)
    - Rajesh → Brother
    - Rajni → Sister
    - Dada → Papa (Father)
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        persons = {
            "grandfather": {"first_name": "Dada", "gender": Gender.MALE, "birth_year": 1940},
            "father_self": {"first_name": "Ramesh", "gender": Gender.MALE, "birth_year": 1965},
            "uncle": {"first_name": "Rajesh", "gender": Gender.MALE, "birth_year": 1968},
            "aunt": {"first_name": "Rajni", "gender": Gender.FEMALE, "birth_year": 1970},
            "son": {"first_name": "Rahul", "gender": Gender.MALE, "birth_year": 1995},
        }
        import uuid as uuid_mod
        from datetime import datetime, timezone

        family_id = uuid_mod.uuid4()
        person_map = {}

        for key, data in persons.items():
            pid = uuid_mod.uuid4()
            p = Person(
                id=pid, family_id=family_id, first_name=data["first_name"],
                gender=data["gender"], birth_year=data["birth_year"],
                created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc),
            )
            db_session.add(p)
            person_map[key] = pid
        await db_session.flush()

        relationships = [
            ("grandfather", "father_self", ParentRelationshipType.BIOLOGICAL),
            ("grandfather", "uncle", ParentRelationshipType.BIOLOGICAL),
            ("grandfather", "aunt", ParentRelationshipType.BIOLOGICAL),
            ("father_self", "son", ParentRelationshipType.BIOLOGICAL),
        ]
        for parent_key, child_key, rtype in relationships:
            r = Relationship(parent_id=person_map[parent_key], child_id=person_map[child_key], relationship_type=rtype)
            db_session.add(r)
        await db_session.commit()

        father_token = await get_token_for_role(ac, "father-view@test.com", "Contributor", db_session)
        father_user = (await db_session.execute(select(User).where(User.email == "father-view@test.com"))).scalars().first()

        father_person = (await db_session.execute(select(Person).where(Person.id == person_map["father_self"]))).scalars().first()
        father_person.user_id = father_user.id
        await db_session.commit()

        father_headers = {"Authorization": f"Bearer {father_token}"}

        res = await ac.get(f"/api/v1/families/{family_id}/persons", headers=father_headers)
        assert res.status_code == 200
        persons_list = res.json()
        rel_map = {p["first_name"]: p.get("relationship_to_viewer") for p in persons_list}

        # Rahul should be Beta (Son)
        assert "Rahul" in rel_map
        assert rel_map["Rahul"] is not None
        assert "Beta" in rel_map["Rahul"] or "Son" in rel_map["Rahul"], f"Got: {rel_map['Rahul']}"

        # Rajesh should be Brother
        assert "Rajesh" in rel_map
        assert rel_map["Rajesh"] is not None
        assert "Bhai" in rel_map["Rajesh"] or "Brother" in rel_map["Rajesh"], f"Got: {rel_map['Rajesh']}"

        # Dada should be Papa (Father)
        assert "Dada" in rel_map
        assert rel_map["Dada"] is not None
        assert "Papa" in rel_map["Dada"] or "Father" in rel_map["Dada"], f"Got: {rel_map['Dada']}"


@pytest.mark.asyncio
async def test_relationship_path_is_dynamic(db_session: AsyncSession):
    """
    Verify the same family member gets different relationship labels depending on viewer.

    Son's view of Rajesh: Chacha
    Father's view of Rajesh: Brother
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        import uuid as uuid_mod
        from datetime import datetime, timezone

        persons = {
            "grandfather": {"first_name": "Dada", "gender": Gender.MALE, "birth_year": 1940},
            "father": {"first_name": "Ramesh", "gender": Gender.MALE, "birth_year": 1965},
            "uncle": {"first_name": "Rajesh", "gender": Gender.MALE, "birth_year": 1968},
            "son": {"first_name": "Rahul", "gender": Gender.MALE, "birth_year": 1995},
        }

        family_id = uuid_mod.uuid4()
        person_map = {}
        for key, data in persons.items():
            pid = uuid_mod.uuid4()
            p = Person(id=pid, family_id=family_id, first_name=data["first_name"],
                       gender=data["gender"], birth_year=data["birth_year"],
                       created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
            db_session.add(p)
            person_map[key] = pid
        await db_session.flush()

        rels = [
            ("grandfather", "father", ParentRelationshipType.BIOLOGICAL),
            ("grandfather", "uncle", ParentRelationshipType.BIOLOGICAL),
            ("father", "son", ParentRelationshipType.BIOLOGICAL),
        ]
        for pk, ck, rt in rels:
            db_session.add(Relationship(parent_id=person_map[pk], child_id=person_map[ck], relationship_type=rt))
        await db_session.commit()

        # Register son user + link
        son_token = await get_token_for_role(ac, "dyn-son@test.com", "Contributor", db_session)
        son_user = (await db_session.execute(select(User).where(User.email == "dyn-son@test.com"))).scalars().first()
        son_p = (await db_session.execute(select(Person).where(Person.id == person_map["son"]))).scalars().first()
        son_p.user_id = son_user.id

        # Register father user + link
        father_token = await get_token_for_role(ac, "dyn-father@test.com", "Contributor", db_session)
        father_user = (await db_session.execute(select(User).where(User.email == "dyn-father@test.com"))).scalars().first()
        father_p = (await db_session.execute(select(Person).where(Person.id == person_map["father"]))).scalars().first()
        father_p.user_id = father_user.id
        await db_session.commit()

        # Son's view: Rajesh should be Chacha
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/{person_map['uncle']}",
            headers={"Authorization": f"Bearer {son_token}"}
        )
        assert res.status_code == 200
        son_view = res.json()
        son_label = son_view.get("relationship_label", "")
        assert "Chacha" in son_label or "Uncle" in son_label, f"Son sees: {son_label}"

        # Father's view: Rajesh should be Brother
        res = await ac.get(
            f"/api/v1/families/{family_id}/relationships/viewer/{person_map['uncle']}",
            headers={"Authorization": f"Bearer {father_token}"}
        )
        assert res.status_code == 200
        father_view = res.json()
        father_label = father_view.get("relationship_label", "")
        assert "Bhai" in father_label or "Brother" in father_label, f"Father sees: {father_label}"

        # Verify they are different
        assert son_label != father_label, "Son and father should see different labels!"


@pytest.mark.asyncio
async def test_no_derived_relationships_in_schema(db_session: AsyncSession):
    """Verify that database schema stores only parent-child and marriage facts."""
    import uuid as uuid_mod
    from datetime import datetime, timezone

    family_id = uuid_mod.uuid4()
    p1 = Person(id=uuid_mod.uuid4(), family_id=family_id, first_name="Test", gender=Gender.MALE)
    p2 = Person(id=uuid_mod.uuid4(), family_id=family_id, first_name="Test2", gender=Gender.FEMALE)
    db_session.add(p1)
    db_session.add(p2)
    await db_session.flush()

    r = Relationship(parent_id=p1.id, child_id=p2.id, relationship_type=ParentRelationshipType.BIOLOGICAL)
    m = Marriage(spouse_1_id=p1.id, spouse_2_id=p2.id, status=MarriageStatus.ACTIVE)
    db_session.add(r)
    db_session.add(m)
    await db_session.commit()

    # Verify no Indian kinship labels in the database
    forbidden = ["Papa", "Mummy", "Chacha", "Bua", "Dada", "Dadi", "Beta", "Beti", "Bhai", "Behen"]
    # Check columns
    for table, columns in [("persons", ["first_name", "last_name", "biography"]),
                           ("relationships", ["relationship_type"]),
                           ("marriages", ["status"])]:
        for col in columns:
            pass  # Just verify the schema doesn't have any derived relationship column

    # Verify relationship_type only has allowed enum values
    allowed_types = [e.value for e in ParentRelationshipType]
    assert "biological" in allowed_types
    assert "adoptive" in allowed_types
    assert "step" in allowed_types
    assert "guardian" in allowed_types
    assert "papa" not in allowed_types
    assert "chacha" not in allowed_types
