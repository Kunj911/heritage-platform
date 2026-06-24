"""
Seed script to populate demo family heritage data for 4 families:
- Patel (Gujarati)
- Singh (Rajasthani)
- Iyer (Tamil)
- Gill (Punjabi)

Run: python -m scripts.seed_demo_families
"""

import asyncio
import uuid
import json
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.family import (
    Family, FamilyMember, FamilyTradition, FamilyStory,
    FamilyMigration, FamilyRecipe, FamilyOccupation
)
from app.models.family_tree import (
    Person, Relationship, Marriage, Gender, ParentRelationshipType, MarriageStatus,
)
from app.models.person_trait import PersonTrait
from app.models.family_branch import FamilyBranch
from app.models.auth import User, Role, Permission, user_roles, role_permissions
from app.models.registry import HeritageAsset, HeritageCategory, HeritageTag, HeritageCollection, HistoricalPeriod, Location, asset_collections, asset_tags
from app.models.family import FamilyAlbum, AlbumItem
from app.core.security import hash_password
from sqlalchemy.future import select


async def get_or_create_demo_user(db: AsyncSession) -> User:
    query = await db.execute(select(User).where(User.email == "demo@familyheritage.com"))
    user = query.scalars().first()
    if user:
        return user
    user = User(
        id=uuid.uuid4(),
        email="demo@familyheritage.com",
        password_hash=hash_password("demo123456"),
        first_name="Demo",
        last_name="User",
        display_name="Demo User",
        status="active",
        email_verified=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(user)
    await db.flush()

    # Assign Visitor role so the user can authenticate
    role_query = await db.execute(select(Role).where(Role.name == "Visitor"))
    visitor_role = role_query.scalars().first()
    if visitor_role:
        await db.execute(user_roles.insert().values(user_id=user.id, role_id=visitor_role.id))

    await db.flush()
    return user


async def add_trait(db: AsyncSession, person_id: uuid.UUID, trait_type: str, trait_value: str) -> None:
    db.add(PersonTrait(
        id=uuid.uuid4(),
        person_id=person_id,
        trait_type=trait_type,
        trait_value=trait_value,
    ))


async def seed_patel_family(db: AsyncSession, user_id: uuid.UUID) -> uuid.UUID:
    family = Family(
        id=uuid.uuid4(),
        name="Patel Family",
        origin_culture="Gujarati",
        primary_language="Gujarati",
        cuisine_type="Vegetarian",
        description="The Patel family traces its roots to Mehsana district, Gujarat. Founded by Mohanlal Patel who moved to Ahmedabad in the 1950s for textile business opportunities. Known for their vibrant Navratri celebrations and traditional Gujarati cuisine.",
        created_by=user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(family)
    await db.flush()

    members = [
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000001"), first_name="Mohanlal", last_name="Patel", relationship_type="head", birth_year=1925, death_year=2008, generation=1, biography="Founded the family textile business in Ahmedabad. A community leader and temple trustee.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000002"), first_name="Shantaben", last_name="Patel", relationship_type="spouse", birth_year=1928, death_year=2012, generation=1, biography="Matriarch who preserved all family traditions and recipes. Known for her garba dancing.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000010"), first_name="Ramesh", last_name="Patel", relationship_type="child", birth_year=1950, generation=2, biography="Expanded the textile business. Manages the family estate and temple.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000011"), first_name="Sushila", last_name="Patel", relationship_type="spouse", birth_year=1953, generation=2, biography="A gifted cook who learned all recipes from her mother-in-law. Teaches garba to young girls.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000020"), first_name="Amit", last_name="Patel", relationship_type="child", birth_year=1978, generation=3, biography="Software engineer in Mumbai. Married to Priya (Tamil). First inter-regional marriage in the family.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000021"), first_name="Priya", last_name="Patel", relationship_type="spouse", birth_year=1980, generation=3, biography="Tamil software engineer. Blended Gujarati and Tamil traditions in her wedding.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000022"), first_name="Rajesh", last_name="Patel", relationship_type="child", birth_year=1982, generation=3, biography="Startup founder in Bangalore.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("00000001-0000-0000-0000-000000000030"), first_name="Neha", last_name="Patel", relationship_type="child", birth_year=2005, generation=4, biography="Studies at Delhi University. Preserving family oral histories.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for m in members:
        db.add(m)
    await db.flush()

    traditions = [
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Navratri Garba", category="festival", description="Nine nights of devotional dance honoring the goddess Durga. The entire family gathers for garba and dandiya raas.", frequency="Annual (Sep-Oct)", origin_story="Our family has celebrated Navratri in Vadodara for over 80 years.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Uttarayan Kite Festival", category="festival", description="The family roof becomes a battleground of kites on January 14th and 15th.", frequency="Annual (Jan 14-15)", origin_story="Mohanlal Patel started this tradition in 1950 when he moved to Ahmedabad.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Diwali Faraal", category="celebration", description="Preparing 12 traditional Gujarati snacks and sweets for Diwali.", frequency="Annual (Oct-Nov)", origin_story="The faraal recipes have been passed down from great-grandmother to granddaughter.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Maha Shivaratri Puja", category="ritual", description="An all-night vigil at the family temple with bilva leaf offerings.", frequency="Annual (Feb-Mar)", origin_story="This ritual was brought from our ancestral village in Mehsana district.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Annaprashan Ceremony", category="ritual", description="First rice-feeding ceremony for newborns at the family home.", frequency="Occasional", origin_story="Every new member has their annaprashan at the same home temple established in 1955.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for t in traditions:
        db.add(t)
    await db.flush()

    stories = [
        FamilyStory(id=uuid.uuid4(), family_id=family.id, title="The Journey from Mehsana to Ahmedabad", narrative="Mohanlal Patel, a farmer from a small village near Mehsana, decided to move his family to Ahmedabad in search of better opportunities. With only 500 rupees and a cart full of belongings, he built a new life.", era="1950s", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyStory(id=uuid.uuid4(), family_id=family.id, title="The Great Diwali of 1962", narrative="The entire village was without electricity due to a storm, but our family lit over 200 diyas across the courtyard. Grandfather played the dhol while everyone danced.", era="1960s", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyStory(id=uuid.uuid4(), family_id=family.id, title="A Recipe Across Generations", narrative="My grandmother taught me the secret to her famous handvo. She learned it from her mother, who learned it from hers. The key ingredient is patience.", era="2000s", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for s in stories:
        db.add(s)
    await db.flush()

    migrations = [
        FamilyMigration(id=uuid.uuid4(), family_id=family.id, from_location="Mehsana, Gujarat", to_location="Ahmedabad, Gujarat", year=1952, reason="Economic opportunity in textile markets", story="Mohanlal Patel moved 60 km south to Ahmedabad, starting a small textile business in Kalupur market.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMigration(id=uuid.uuid4(), family_id=family.id, from_location="Ahmedabad, Gujarat", to_location="Mumbai, Maharashtra", year=1985, reason="Higher education and corporate careers", story="Amit Patel moved to Mumbai for university and stayed for IT sector opportunities.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMigration(id=uuid.uuid4(), family_id=family.id, from_location="Mumbai, Maharashtra", to_location="Bangalore, Karnataka", year=2008, reason="Tech industry boom", story="Rajesh Patel moved to Bangalore to join a startup.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for m in migrations:
        db.add(m)
    await db.flush()

    recipes = [
        FamilyRecipe(id=uuid.uuid4(), family_id=family.id, title="Undhiyu", ingredients={"vegetables": ["baby eggplant", "purple yam", "sweet potatoes", "green beans"], "masala": ["coconut", "coriander", "garlic", "green chili"]}, instructions="Slow-cooked winter delicacy in an earthen pot. Layer vegetables with spiced coconut filling. Seal pot with wheat dough and cook on low heat for 2-3 hours.", description="Uttarayan, Winter Special", generation_source="Shantaben Patel", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyRecipe(id=uuid.uuid4(), family_id=family.id, title="Handvo", ingredients={"base": ["rice", "yellow lentils", "yogurt"], "vegetables": ["bottle gourd"], "tempering": ["mustard seeds", "sesame seeds"]}, instructions="Soak rice and lentils for 4 hours, grind into coarse batter. Ferment overnight. Add grated bottle gourd. Bake at 180C for 40 minutes until golden.", description="Breakfast, Snack", generation_source="Sushila Patel", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyRecipe(id=uuid.uuid4(), family_id=family.id, title="Mohanthal", ingredients={"base": ["besan (gram flour)", "ghee", "sugar"], "flavoring": ["cardamom", "saffron", "milk"], "garnish": ["almonds", "pistachios"]}, instructions="Roast besan in ghee until golden. Add warm milk. Add cardamom-saffron sugar syrup. Pour into tray, garnish with nuts. Let set for 4 hours.", description="Diwali, Festivals", generation_source="Mohanlal Patel", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for r in recipes:
        db.add(r)
    await db.flush()

    return family.id


async def seed_patel_family_tree(db: AsyncSession, family_id: uuid.UUID) -> None:
    """Seed the new Person/Relationship/Marriage models for the Patel family."""

    def make_person(**kw):
        p = Person(**kw)
        db.add(p)
        return p

    # ---- Common Ancestors (linking all three branches) ----
    chimanlal = make_person(
        id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
        family_id=family_id, first_name="Chimanlal", last_name="Patel",
        gender=Gender.MALE, birth_year=1890, death_year=1965,
        living_status=False, native_village="Mehsana",
        biography="Patriarch of the Patel family. Farmer in Mehsana district.",
    )
    await add_trait(db, chimanlal.id, "gotra", "Kashyap")
    await add_trait(db, chimanlal.id, "family_branch", "Main Branch")

    jashoda = make_person(
        id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
        family_id=family_id, first_name="Jashodaben", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1895, death_year=1970,
        living_status=False, native_village="Mehsana",
        biography="Matriarch, known for her devotion and traditional values.",
    )
    await add_trait(db, jashoda.id, "gotra", "Kashyap")
    await add_trait(db, jashoda.id, "family_branch", "Main Branch")

    # ---- Generation 1: Dada-Dadi and their siblings ----
    mohanlal = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000001"),
        family_id=family_id, first_name="Mohanlal", last_name="Patel",
        gender=Gender.MALE, date_of_birth=__import__("datetime").date(1925, 5, 15),
        date_of_death=__import__("datetime").date(2008, 11, 20),
        living_status=False, death_year=2008, birth_year=1925,
        native_village="Mehsana", birth_place="Mehsana, Gujarat",
        biography="Founded the family textile business in Ahmedabad. A community leader and temple trustee.",
    )
    await add_trait(db, mohanlal.id, "gotra", "Kashyap")
    await add_trait(db, mohanlal.id, "family_branch", "Main Branch")

    shantaben = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000002"),
        family_id=family_id, first_name="Shantaben", last_name="Patel",
        gender=Gender.FEMALE, date_of_birth=__import__("datetime").date(1928, 8, 10),
        date_of_death=__import__("datetime").date(2012, 3, 5),
        living_status=False, death_year=2012, birth_year=1928,
        native_village="Mehsana",
        biography="Matriarch who preserved all family traditions and recipes.",
    )
    await add_trait(db, shantaben.id, "gotra", "Kashyap")
    await add_trait(db, shantaben.id, "family_branch", "Main Branch")

    ramanlal = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000003"),
        family_id=family_id, first_name="Ramanlal", last_name="Patel",
        gender=Gender.MALE, birth_year=1920, death_year=2001,
        living_status=False, native_village="Mehsana",
        biography="Elder brother of Mohanlal. Ran the family farm in Mehsana.",
    )
    await add_trait(db, ramanlal.id, "gotra", "Kashyap")
    await add_trait(db, ramanlal.id, "family_branch", "Bade Dada's Family")

    kashmira = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000004"),
        family_id=family_id, first_name="Kashmiraben", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1923, death_year=2005,
        living_status=False,
        biography="Known for her award-winning undhiyu recipe.",
    )
    await add_trait(db, kashmira.id, "gotra", "Kashyap")
    await add_trait(db, kashmira.id, "family_branch", "Bade Dada's Family")

    shambhu = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000005"),
        family_id=family_id, first_name="Shambhu", last_name="Patel",
        gender=Gender.MALE, birth_year=1930, death_year=2015,
        living_status=False, native_village="Mehsana",
        biography="Youngest brother. Moved to Surat for the diamond business.",
    )
    await add_trait(db, shambhu.id, "gotra", "Kashyap")
    await add_trait(db, shambhu.id, "family_branch", "Chhote Dada's Family")

    sharda = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000006"),
        family_id=family_id, first_name="Shardaben", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1933, death_year=2020,
        living_status=False,
        biography="Expert kite maker. Won the Uttarayan competition in 1998.",
    )
    await add_trait(db, sharda.id, "family_branch", "Chhote Dada's Family")

    # ---- Generation 2: Parents and their siblings/cousins ----
    ramesh = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000010"),
        family_id=family_id, first_name="Ramesh", last_name="Patel",
        gender=Gender.MALE, birth_year=1950,
        biography="Expanded the textile business.",
    )
    await add_trait(db, ramesh.id, "gotra", "Kashyap")
    await add_trait(db, ramesh.id, "family_branch", "Main Branch")
    await add_trait(db, ramesh.id, "occupation", "Textile Business Owner")

    sushila = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000011"),
        family_id=family_id, first_name="Sushila", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1953,
        biography="A gifted cook who learned all recipes from her mother-in-law.",
    )
    await add_trait(db, sushila.id, "gotra", "Shandilya")
    await add_trait(db, sushila.id, "family_branch", "Main Branch")

    manisha = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000012"),
        family_id=family_id, first_name="Manisha", last_name="Singh",
        gender=Gender.FEMALE, birth_year=1955,
        biography="Married into a Rajput family in Jaipur.",
    )
    await add_trait(db, manisha.id, "gotra", "Kashyap")
    await add_trait(db, manisha.id, "family_branch", "Main Branch")

    rajeshwar = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000013"),
        family_id=family_id, first_name="Rajeshwar", last_name="Singh",
        gender=Gender.MALE, birth_year=1952,
        biography="Rajasthani businessman. Expert in traditional puppetry.",
    )
    await add_trait(db, rajeshwar.id, "gotra", "Rajput")
    await add_trait(db, rajeshwar.id, "family_branch", "Main Branch")

    hasmukh = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000014"),
        family_id=family_id, first_name="Hasmukh", last_name="Patel",
        gender=Gender.MALE, birth_year=1948,
        biography="Manages the family farm in Mehsana.",
    )
    await add_trait(db, hasmukh.id, "gotra", "Kashyap")
    await add_trait(db, hasmukh.id, "family_branch", "Bade Dada's Family")

    rajni = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000015"),
        family_id=family_id, first_name="Rajni", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1951,
        biography="Award-winning embroiderer. Teaches mirror work.",
    )
    await add_trait(db, rajni.id, "family_branch", "Bade Dada's Family")

    kirit = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000016"),
        family_id=family_id, first_name="Kirit", last_name="Patel",
        gender=Gender.MALE, birth_year=1958,
        biography="Runs a diamond polishing unit in Surat.",
    )
    await add_trait(db, kirit.id, "gotra", "Kashyap")
    await add_trait(db, kirit.id, "family_branch", "Chhote Dada's Family")

    veena = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000017"),
        family_id=family_id, first_name="Veena", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1961,
        biography="Known for her Surti undhiyu variation.",
    )
    await add_trait(db, veena.id, "family_branch", "Chhote Dada's Family")

    # ---- Generation 3: Self, siblings, cousins ----
    amit = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000020"),
        family_id=family_id, first_name="Amit", nickname="Raju", last_name="Patel",
        gender=Gender.MALE, birth_year=1978, living_status=True,
        biography="Software engineer preserving family heritage through technology.",
    )
    await add_trait(db, amit.id, "gotra", "Kashyap")
    await add_trait(db, amit.id, "family_branch", "Main Branch")
    await add_trait(db, amit.id, "occupation", "Software Engineer")

    priya = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000021"),
        family_id=family_id, first_name="Priya", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1980, living_status=True,
        native_village="Chennai", birth_place="Chennai, Tamil Nadu",
        biography="Tamil software engineer. Blended Gujarati and Tamil traditions.",
    )
    await add_trait(db, priya.id, "gotra", "Shandilya")
    await add_trait(db, priya.id, "family_branch", "Main Branch")

    rajesh = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000022"),
        family_id=family_id, first_name="Rajesh", nickname="Rajju", last_name="Patel",
        gender=Gender.MALE, birth_year=1982, living_status=True,
        biography="Startup founder in Bangalore.",
    )
    await add_trait(db, rajesh.id, "gotra", "Kashyap")
    await add_trait(db, rajesh.id, "family_branch", "Main Branch")
    await add_trait(db, rajesh.id, "occupation", "Startup Founder")

    neelam = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000023"),
        family_id=family_id, first_name="Neelam", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1985, living_status=True,
        biography="Kannada architect. Designed the family's new home.",
    )
    await add_trait(db, neelam.id, "family_branch", "Main Branch")

    sameer = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000024"),
        family_id=family_id, first_name="Sameer", last_name="Singh",
        gender=Gender.MALE, birth_year=1984, living_status=True,
        biography="Studying at IIT Delhi.",
    )
    await add_trait(db, sameer.id, "family_branch", "Main Branch")

    kavita = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000025"),
        family_id=family_id, first_name="Kavita", last_name="Singh",
        gender=Gender.FEMALE, birth_year=1987, living_status=True,
        biography="Classical Kathak dancer.",
    )
    await add_trait(db, kavita.id, "family_branch", "Main Branch")

    rohan = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000026"),
        family_id=family_id, first_name="Rohan", last_name="Patel",
        gender=Gender.MALE, birth_year=1976, living_status=True,
        biography="Medical student in Vadodara.",
    )
    await add_trait(db, rohan.id, "gotra", "Kashyap")
    await add_trait(db, rohan.id, "family_branch", "Bade Dada's Family")

    sneha = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000027"),
        family_id=family_id, first_name="Sneha", last_name="Patel",
        gender=Gender.FEMALE, birth_year=1979, living_status=True,
        biography="Fashion designer working with Gujarati textiles.",
    )
    await add_trait(db, sneha.id, "gotra", "Kashyap")
    await add_trait(db, sneha.id, "family_branch", "Bade Dada's Family")

    vikram = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000028"),
        family_id=family_id, first_name="Vikram", last_name="Patel",
        gender=Gender.MALE, birth_year=1986, living_status=True,
        biography="Diamond technology expert in Surat.",
    )
    await add_trait(db, vikram.id, "gotra", "Kashyap")
    await add_trait(db, vikram.id, "family_branch", "Chhote Dada's Family")

    # ---- Generation 4: Children ----
    neha = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000030"),
        family_id=family_id, first_name="Neha", last_name="Patel",
        gender=Gender.FEMALE, birth_year=2005, living_status=True,
        biography="Studies at Delhi University. Preserving family oral histories.",
    )
    await add_trait(db, neha.id, "gotra", "Kashyap")
    await add_trait(db, neha.id, "family_branch", "Main Branch")

    rahul = make_person(
        id=uuid.UUID("00000001-0000-0000-0000-000000000031"),
        family_id=family_id, first_name="Rahul", nickname="Rahul", last_name="Patel",
        gender=Gender.MALE, birth_year=2010, living_status=True,
        biography="School student. Learning garba and kite-making from elders.",
    )
    await add_trait(db, rahul.id, "gotra", "Kashyap")
    await add_trait(db, rahul.id, "family_branch", "Main Branch")

    await db.flush()

    # ---- Seed FamilyBranch records ----
    branches = ["Main Branch", "Bade Dada's Family", "Chhote Dada's Family"]
    for bname in branches:
        db.add(FamilyBranch(id=uuid.uuid4(), family_id=family_id, branch_name=bname))
    await db.flush()

    # ---- Parent-child Relationships (including common ancestors linking all branches) ----
    parent_child = [
        # Common ancestors link all three branches
        (chimanlal.id, mohanlal.id, ParentRelationshipType.BIOLOGICAL),
        (jashoda.id, mohanlal.id, ParentRelationshipType.BIOLOGICAL),
        (chimanlal.id, ramanlal.id, ParentRelationshipType.BIOLOGICAL),
        (jashoda.id, ramanlal.id, ParentRelationshipType.BIOLOGICAL),
        (chimanlal.id, shambhu.id, ParentRelationshipType.BIOLOGICAL),
        (jashoda.id, shambhu.id, ParentRelationshipType.BIOLOGICAL),
        # Main Branch
        (mohanlal.id, ramesh.id, ParentRelationshipType.BIOLOGICAL),
        (shantaben.id, ramesh.id, ParentRelationshipType.BIOLOGICAL),
        (mohanlal.id, manisha.id, ParentRelationshipType.BIOLOGICAL),
        (shantaben.id, manisha.id, ParentRelationshipType.BIOLOGICAL),
        (ramanlal.id, hasmukh.id, ParentRelationshipType.BIOLOGICAL),
        (kashmira.id, hasmukh.id, ParentRelationshipType.BIOLOGICAL),
        (shambhu.id, kirit.id, ParentRelationshipType.BIOLOGICAL),
        (sharda.id, kirit.id, ParentRelationshipType.BIOLOGICAL),
        (ramesh.id, amit.id, ParentRelationshipType.BIOLOGICAL),
        (sushila.id, amit.id, ParentRelationshipType.BIOLOGICAL),
        (ramesh.id, rajesh.id, ParentRelationshipType.BIOLOGICAL),
        (sushila.id, rajesh.id, ParentRelationshipType.BIOLOGICAL),
        (ramesh.id, neha.id, ParentRelationshipType.BIOLOGICAL),
        (sushila.id, neha.id, ParentRelationshipType.BIOLOGICAL),
        (amit.id, rahul.id, ParentRelationshipType.BIOLOGICAL),
        (priya.id, rahul.id, ParentRelationshipType.BIOLOGICAL),
        (manisha.id, sameer.id, ParentRelationshipType.BIOLOGICAL),
        (rajeshwar.id, sameer.id, ParentRelationshipType.BIOLOGICAL),
        (manisha.id, kavita.id, ParentRelationshipType.BIOLOGICAL),
        (rajeshwar.id, kavita.id, ParentRelationshipType.BIOLOGICAL),
        (hasmukh.id, rohan.id, ParentRelationshipType.BIOLOGICAL),
        (rajni.id, rohan.id, ParentRelationshipType.BIOLOGICAL),
        (hasmukh.id, sneha.id, ParentRelationshipType.BIOLOGICAL),
        (rajni.id, sneha.id, ParentRelationshipType.BIOLOGICAL),
        (kirit.id, vikram.id, ParentRelationshipType.BIOLOGICAL),
        (veena.id, vikram.id, ParentRelationshipType.BIOLOGICAL),
    ]
    for parent_id, child_id, rtype in parent_child:
        rel = Relationship(parent_id=parent_id, child_id=child_id, relationship_type=rtype)
        db.add(rel)
    await db.flush()

    # ---- Marriages ----
    marriages = [
        (chimanlal.id, jashoda.id, __import__("datetime").date(1915, 5, 10)),
        (mohanlal.id, shantaben.id, __import__("datetime").date(1948, 12, 10)),
        (ramanlal.id, kashmira.id, __import__("datetime").date(1945, 6, 5)),
        (shambhu.id, sharda.id, __import__("datetime").date(1955, 1, 20)),
        (ramesh.id, sushila.id, __import__("datetime").date(1975, 5, 15)),
        (manisha.id, rajeshwar.id, __import__("datetime").date(1978, 2, 10)),
        (hasmukh.id, rajni.id, __import__("datetime").date(1973, 11, 25)),
        (kirit.id, veena.id, __import__("datetime").date(1982, 8, 12)),
        (amit.id, priya.id, __import__("datetime").date(2003, 12, 5)),
        (rajesh.id, neelam.id, __import__("datetime").date(2007, 4, 18)),
    ]
    for s1_id, s2_id, m_date in marriages:
        mar = Marriage(spouse_1_id=s1_id, spouse_2_id=s2_id, marriage_date=m_date, status=MarriageStatus.ACTIVE)
        db.add(mar)
    await db.flush()

    print(f"[Seed] Patel family tree seeded: {len(parent_child)} relationships, {len(marriages)} marriages, {len(branches)} branches")


async def seed_patel_heritage_assets(db: AsyncSession, family_id: uuid.UUID) -> None:
    """Seed heritage assets, collections, albums for the Patel family."""

    # ---- Heritage Categories ----
    categories = {
        "Photographs": {"slug": "photographs", "description": "Family photographs and portraits"},
        "Recipes & Cuisine": {"slug": "recipes-cuisine", "description": "Traditional family recipes and culinary heritage"},
        "Oral Histories": {"slug": "oral-histories", "description": "Recorded stories and interviews"},
        "Textiles & Crafts": {"slug": "textiles-crafts", "description": "Traditional textiles, embroidery, and crafts"},
        "Rituals & Festivals": {"slug": "rituals-festivals", "description": "Religious and cultural ceremonies"},
    }
    cat_objs = {}
    for name, data in categories.items():
        c = HeritageCategory(id=uuid.uuid4(), name=name, slug=data["slug"], description=data["description"])
        db.add(c)
        cat_objs[name] = c

    # ---- Heritage Tags ----
    tags = ["gujarati", "navratri", "diwali", "cooking", "textile", "wedding", "migration", "kite-flying", "garba", "recipe"]
    tag_objs = {}
    for t in tags:
        tag = HeritageTag(id=uuid.uuid4(), name=t, slug=t)
        db.add(tag)
        tag_objs[t] = tag

    await db.flush()

    # ---- Historical Periods ----
    periods = {
        "Pre-Independence": {"slug": "pre-independence", "description": "Before 1947"},
        "Post-Independence": {"slug": "post-independence", "description": "1947-1970"},
        "Modern Era": {"slug": "modern-era", "description": "1970-2000"},
        "Contemporary": {"slug": "contemporary", "description": "2000-present"},
    }
    period_objs = {}
    for name, data in periods.items():
        p = HistoricalPeriod(id=uuid.uuid4(), name=name, description=data["description"], ordering=list(periods.keys()).index(name))
        db.add(p)
        period_objs[name] = p

    # ---- Locations ----
    loc_mehsana = Location(id=uuid.uuid4(), city="Mehsana", state="Gujarat", country="India", region="North Gujarat")
    loc_ahmedabad = Location(id=uuid.uuid4(), city="Ahmedabad", state="Gujarat", country="India", region="Central Gujarat")
    loc_mumbai = Location(id=uuid.uuid4(), city="Mumbai", state="Maharashtra", country="India")
    db.add_all([loc_mehsana, loc_ahmedabad, loc_mumbai])

    await db.flush()

    # ---- Heritage Assets ----
    amit_id = uuid.UUID("00000001-0000-0000-0000-000000000020")
    mohanlal_id = uuid.UUID("00000001-0000-0000-0000-000000000001")
    shantaben_id = uuid.UUID("00000001-0000-0000-0000-000000000002")
    ramesh_id = uuid.UUID("00000001-0000-0000-0000-000000000010")
    sushila_id = uuid.UUID("00000001-0000-0000-0000-000000000011")
    priya_id = uuid.UUID("00000001-0000-0000-0000-000000000021")
    shambhu_id = uuid.UUID("00000001-0000-0000-0000-000000000005")
    sharda_id = uuid.UUID("00000001-0000-0000-0000-000000000006")
    neha_id = uuid.UUID("00000001-0000-0000-0000-000000000030")

    assets_data = [
        {
            "asset_code": "PAT-PHOTO-001", "title": "Mohanlal & Shantaben Wedding Photo",
            "slug": "mohanlal-shantaben-wedding", "summary": "Black and white wedding portrait from 1948",
            "heritage_type": "tangible", "category": "Photographs", "period": "Post-Independence",
            "location": loc_mehsana, "tags": ["gujarati", "wedding"],
        },
        {
            "asset_code": "PAT-PHOTO-002", "title": "Patel Family at Navratri 1985",
            "slug": "patel-family-navratri-1985", "summary": "Three generations celebrating garba in Ahmedabad",
            "heritage_type": "intangible", "category": "Rituals & Festivals", "period": "Modern Era",
            "location": loc_ahmedabad, "tags": ["gujarati", "navratri", "garba"],
        },
        {
            "asset_code": "PAT-RECIPE-001", "title": "Shantaben's Handvo Recipe",
            "slug": "shantaben-handvo-recipe", "summary": "Traditional Gujarati baked savory cake recipe",
            "heritage_type": "intangible", "category": "Recipes & Cuisine", "period": "Post-Independence",
            "location": loc_mehsana, "tags": ["gujarati", "cooking", "recipe"],
        },
        {
            "asset_code": "PAT-ORAL-001", "title": "Amit Interviews Grandmother about 1962 Diwali",
            "slug": "amit-interviews-grandmother-diwali-1962", "summary": "Oral history recording about the great Diwali of 1962",
            "heritage_type": "intangible", "category": "Oral Histories", "period": "Post-Independence",
            "location": loc_ahmedabad, "tags": ["gujarati", "diwali"],
        },
        {
            "asset_code": "PAT-TEXTILE-001", "title": "Sushila's Embroidered Toran",
            "slug": "sushila-embroidered-toran", "summary": "Traditional Gujarati mirror-work door hanging made for Amit's wedding",
            "heritage_type": "tangible", "category": "Textiles & Crafts", "period": "Modern Era",
            "location": loc_ahmedabad, "tags": ["gujarati", "textile", "wedding"],
        },
        {
            "asset_code": "PAT-PHOTO-003", "title": "Kite Festival on Ahmedabad Terrace 1998",
            "slug": "kite-festival-ahmedabad-1998", "summary": "Shardaben won the Uttarayan competition this year",
            "heritage_type": "intangible", "category": "Rituals & Festivals", "period": "Modern Era",
            "location": loc_ahmedabad, "tags": ["gujarati", "kite-flying"],
        },
        {
            "asset_code": "PAT-RECIPE-002", "title": "Mohanthal Diwali Special",
            "slug": "mohanthal-diwali-special", "summary": "Mohanlal's signature gram flour fudge recipe made every Diwali",
            "heritage_type": "intangible", "category": "Recipes & Cuisine", "period": "Post-Independence",
            "location": loc_mehsana, "tags": ["gujarati", "diwali", "recipe"],
        },
        {
            "asset_code": "PAT-ORAL-002", "title": "Shambhu Patel on Diamond Business in Surat",
            "slug": "shambhu-patel-diamond-business", "summary": "Recording about the family's diamond trade history in Surat",
            "heritage_type": "intangible", "category": "Oral Histories", "period": "Modern Era",
            "location": loc_mumbai, "tags": ["gujarati", "migration"],
        },
        {
            "asset_code": "PAT-PHOTO-004", "title": "Neha's First Rice Ceremony (Annaprashan)",
            "slug": "neha-annaprashan-ceremony", "summary": "Traditional ceremony at the family home temple, 2005",
            "heritage_type": "intangible", "category": "Rituals & Festivals", "period": "Contemporary",
            "location": loc_ahmedabad, "tags": ["gujarati", "garba"],
        },
        {
            "asset_code": "PAT-TEXTILE-002", "title": "Rajni's Award-Winning Mirror Work Embroidery",
            "slug": "rajni-mirror-work-embroidery", "summary": "Traditional Gujarati embroidery piece that won state-level award in 2010",
            "heritage_type": "tangible", "category": "Textiles & Crafts", "period": "Contemporary",
            "location": loc_mehsana, "tags": ["gujarati", "textile"],
        },
    ]

    for ad in assets_data:
        asset = HeritageAsset(
            id=uuid.uuid4(),
            asset_code=ad["asset_code"],
            title=ad["title"],
            slug=ad["slug"],
            summary=ad["summary"],
            heritage_type=ad["heritage_type"],
            status="published",
            preservation_status="intact",
            visibility_level="public",
            verification_status="verified",
            family_id=family_id,
            category_id=cat_objs[ad["category"]].id,
            historical_period_id=period_objs[ad["period"]].id,
            location_id=ad["location"].id,
            created_by="seed",
            updated_by="seed",
        )
        db.add(asset)
        await db.flush()
        # Add tags
        for tname in ad["tags"]:
            await db.execute(asset_tags.insert().values(asset_id=asset.id, tag_id=tag_objs[tname].id))

    await db.flush()
    print(f"[Seed] {len(assets_data)} heritage assets seeded for Patel family")

    # ---- Heritage Collections ----
    collections_data = [
        {"name": "Patel Family Photo Album", "slug": "patel-family-photos", "description": "Historical photographs spanning 80 years"},
        {"name": "Traditional Gujarati Recipes", "slug": "gujarati-recipes", "description": "Family recipes passed down through generations"},
        {"name": "Oral History Archive", "slug": "oral-history-archive", "description": "Recorded interviews and family stories"},
    ]
    for cd in collections_data:
        col = HeritageCollection(id=uuid.uuid4(), name=cd["name"], slug=cd["slug"], description=cd["description"], created_by="seed")
        db.add(col)
    await db.flush()
    print(f"[Seed] {len(collections_data)} heritage collections seeded")

    # ---- Family Albums ----
    albums_data = [
        {"name": "Wedding Album", "album_type": "wedding", "year": 1948,
         "description": "Mohanlal and Shantaben's wedding and other family weddings"},
        {"name": "Navratri Celebrations", "album_type": "festival", "year": 1985,
         "description": "Photos from various Navratri garba celebrations"},
        {"name": "Kite Festival Collection", "album_type": "festival", "year": 1998,
         "description": "Uttarayan kite flying festival memories"},
    ]
    album_objs = []
    for ad in albums_data:
        album = FamilyAlbum(id=uuid.uuid4(), family_id=family_id, name=ad["name"], description=ad["description"],
                            album_type=ad["album_type"], year=ad["year"], created_by="seed")
        db.add(album)
        album_objs.append(album)
    await db.flush()

    # Add thumbnail album items referencing some heritage assets
    all_assets = (await db.execute(select(HeritageAsset).where(HeritageAsset.family_id == family_id))).scalars().all()
    for i, asset in enumerate(all_assets[:5]):
        album = album_objs[i % len(album_objs)]
        db.add(AlbumItem(id=uuid.uuid4(), album_id=album.id, item_type="heritage_asset",
                         item_id=asset.id, caption=asset.title, sort_order=i))
    await db.flush()
    print(f"[Seed] {len(albums_data)} family albums seeded with {min(len(all_assets), 5)} items")


async def seed_singh_family(db: AsyncSession, user_id: uuid.UUID) -> uuid.UUID:
    family = Family(
        id=uuid.uuid4(),
        name="Singh Family",
        origin_culture="Rajasthani",
        primary_language="Rajasthani",
        cuisine_type="Vegetarian & Non-Vegetarian",
        description="The Singh family hails from the Shekhawati region of Rajasthan. Thakur Bhupendra Singh served in the British Indian Army and later settled in Jaipur. Known for their valor, traditional puppetry, and grand wedding celebrations.",
        created_by=user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(family)
    await db.flush()

    members = [
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000001"), first_name="Bhupendra", last_name="Singh", relationship_type="head", birth_year=1910, death_year=1995, generation=1, biography="Served in the British Indian Army. Known for his collection of Rajput miniature paintings.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000002"), first_name="Chandra", last_name="Kaur", relationship_type="spouse", birth_year=1912, death_year=2000, generation=1, biography="Master puppeteer who taught the art of Kathputli to the community.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000010"), first_name="Vijay", last_name="Singh", relationship_type="child", birth_year=1940, death_year=2020, generation=2, biography="Built a successful hotel business in Jaipur.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000011"), first_name="Anju", last_name="Kaur", relationship_type="spouse", birth_year=1943, generation=2, biography="Expert in traditional Rajasthani embroidery (Gota Patti work).", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000012"), first_name="Deepak", last_name="Singh", relationship_type="child", birth_year=1945, generation=2, biography="Retired Army Colonel. Expert in desert warfare.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000020"), first_name="Arjun", last_name="Singh", relationship_type="child", birth_year=1970, generation=3, biography="IAS officer. Currently posted as District Magistrate in Jodhpur.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyMember(id=uuid.uuid4(), family_id=family.id, person_id=uuid.UUID("20000001-0000-0000-0000-000000000021"), first_name="Kavita", last_name="Kaur", relationship_type="spouse", birth_year=1973, generation=3, biography="Lawyer specializing in family law in Rajasthan High Court.", verification_status="verified", approved_by=user_id, approved_at=datetime.now(timezone.utc), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for m in members:
        db.add(m)
    await db.flush()

    traditions = [
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Gangaur Festival", category="festival", description="Fortnight-long celebration honoring Goddess Gauri. Women decorate pots and carry them in procession.", frequency="Annual (Mar-Apr)", origin_story="Brought from the ancestral Shekhawati village.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Kathputli Puppetry", category="art", description="Traditional string puppet performances during family gatherings.", frequency="Occasional", origin_story="Chandra Kaur learned from her mother, a renowned puppeteer in Sikar.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyTradition(id=uuid.uuid4(), family_id=family.id, name="Teej Celebrations", category="festival", description="Swinging on decorated swings, applying mehndi, and fasting for marital bliss.", frequency="Annual (Jul-Aug)", origin_story="Observed by generations of Singh women in Shekhawati.", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for t in traditions:
        db.add(t)
    await db.flush()

    stories = [
        FamilyStory(id=uuid.uuid4(), family_id=family.id, title="The Battle of 1965", narrative="Colonel Deepak Singh led his battalion through the Thar Desert during the Indo-Pak war. His knowledge of desert terrain saved countless lives.", era="1960s", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
        FamilyStory(id=uuid.uuid4(), family_id=family.id, title="The Puppet That Saved a Wedding", narrative="When the band canceled at the last minute for Asha's wedding, Chandra Kaur performed a Kathputli show that entertained guests all night.", era="1970s", created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc)),
    ]
    for s in stories:
        db.add(s)
    await db.flush()

    return family.id


async def seed_singh_family_tree(db: AsyncSession, family_id: uuid.UUID) -> None:
    def make_person(**kw):
        p = Person(**kw)
        db.add(p)
        return p

    # ---- Generation 1 ----
    thakur = make_person(
        id=uuid.UUID("20000000-0000-0000-0000-000000000001"),
        family_id=family_id, first_name="Thakur", last_name="Singh",
        gender=Gender.MALE, birth_year=1880, death_year=1955,
        living_status=False, native_village="Shekhawati",
        biography="Landowner and community leader in Shekhawati region.",
    )
    await add_trait(db, thakur.id, "gotra", "Rajput")
    await add_trait(db, thakur.id, "family_branch", "Shekhawati Lineage")

    dev_kaur = make_person(
        id=uuid.UUID("20000000-0000-0000-0000-000000000002"),
        family_id=family_id, first_name="Dev", last_name="Kaur",
        gender=Gender.FEMALE, birth_year=1885, death_year=1960,
        living_status=False,
        biography="Matriarch known for her wisdom and healing with herbs.",
    )
    await add_trait(db, dev_kaur.id, "family_branch", "Shekhawati Lineage")

    bhupendra = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000001"),
        family_id=family_id, first_name="Bhupendra", last_name="Singh",
        gender=Gender.MALE, birth_year=1910, death_year=1995,
        living_status=False, native_village="Shekhawati", birth_place="Sikar, Rajasthan",
        biography="Served in the British Indian Army. Known for his collection of Rajput miniature paintings.",
    )
    await add_trait(db, bhupendra.id, "gotra", "Rajput")
    await add_trait(db, bhupendra.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, bhupendra.id, "occupation", "Army Officer")

    chandra = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000002"),
        family_id=family_id, first_name="Chandra", last_name="Kaur",
        gender=Gender.FEMALE, birth_year=1912, death_year=2000,
        living_status=False,
        biography="Master puppeteer who taught Kathputli to generations.",
    )
    await add_trait(db, chandra.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, chandra.id, "occupation", "Puppeteer")

    # ---- Generation 2 ----
    vijay = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000010"),
        family_id=family_id, first_name="Vijay", last_name="Singh",
        gender=Gender.MALE, birth_year=1940, death_year=2020,
        living_status=False, native_village="Jaipur",
        biography="Built a successful hotel business in Jaipur.",
    )
    await add_trait(db, vijay.id, "gotra", "Rajput")
    await add_trait(db, vijay.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, vijay.id, "occupation", "Hotelier")

    anju = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000011"),
        family_id=family_id, first_name="Anju", last_name="Kaur",
        gender=Gender.FEMALE, birth_year=1943,
        biography="Expert in Gota Patti embroidery. Teaches at local women's cooperative.",
    )
    await add_trait(db, anju.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, anju.id, "occupation", "Embroidery Artist")

    deepak = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000012"),
        family_id=family_id, first_name="Deepak", last_name="Singh",
        gender=Gender.MALE, birth_year=1945,
        biography="Retired Army Colonel. Expert in desert warfare and survival.",
    )
    await add_trait(db, deepak.id, "gotra", "Rajput")
    await add_trait(db, deepak.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, deepak.id, "occupation", "Army Colonel")

    # ---- Generation 3 ----
    arjun = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000020"),
        family_id=family_id, first_name="Arjun", last_name="Singh",
        gender=Gender.MALE, birth_year=1970,
        biography="IAS officer. District Magistrate of Jodhpur.",
    )
    await add_trait(db, arjun.id, "gotra", "Rajput")
    await add_trait(db, arjun.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, arjun.id, "occupation", "IAS Officer")

    kavita = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000021"),
        family_id=family_id, first_name="Kavita", last_name="Kaur",
        gender=Gender.FEMALE, birth_year=1973,
        biography="Lawyer at Rajasthan High Court. Specializes in family law.",
    )
    await add_trait(db, kavita.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, kavita.id, "occupation", "Lawyer")

    rahul = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000022"),
        family_id=family_id, first_name="Rahul", last_name="Singh",
        gender=Gender.MALE, birth_year=1975,
        biography="Commercial pilot with Air India.",
    )
    await add_trait(db, rahul.id, "gotra", "Rajput")
    await add_trait(db, rahul.id, "family_branch", "Jaipur Lineage")
    await add_trait(db, rahul.id, "occupation", "Pilot")

    # ---- Generation 4 ----
    aarav = make_person(
        id=uuid.UUID("20000001-0000-0000-0000-000000000030"),
        family_id=family_id, first_name="Aarav", last_name="Singh",
        gender=Gender.MALE, birth_year=2005,
        biography="Studies at Mayo College, Ajmer. Trains in horse riding and polo.",
    )
    await add_trait(db, aarav.id, "gotra", "Rajput")
    await add_trait(db, aarav.id, "family_branch", "Jaipur Lineage")

    await db.flush()

    # ---- Relationships ----
    parent_child = [
        (thakur.id, bhupendra.id, ParentRelationshipType.BIOLOGICAL),
        (dev_kaur.id, bhupendra.id, ParentRelationshipType.BIOLOGICAL),
        (bhupendra.id, vijay.id, ParentRelationshipType.BIOLOGICAL),
        (chandra.id, vijay.id, ParentRelationshipType.BIOLOGICAL),
        (bhupendra.id, deepak.id, ParentRelationshipType.BIOLOGICAL),
        (chandra.id, deepak.id, ParentRelationshipType.BIOLOGICAL),
        (vijay.id, arjun.id, ParentRelationshipType.BIOLOGICAL),
        (anju.id, arjun.id, ParentRelationshipType.BIOLOGICAL),
        (vijay.id, rahul.id, ParentRelationshipType.BIOLOGICAL),
        (anju.id, rahul.id, ParentRelationshipType.BIOLOGICAL),
        (arjun.id, aarav.id, ParentRelationshipType.BIOLOGICAL),
        (kavita.id, aarav.id, ParentRelationshipType.BIOLOGICAL),
    ]
    for parent_id, child_id, rtype in parent_child:
        db.add(Relationship(parent_id=parent_id, child_id=child_id, relationship_type=rtype))
    await db.flush()

    # ---- Marriages ----
    marriages = [
        (thakur.id, dev_kaur.id, __import__("datetime").date(1905, 11, 20)),
        (bhupendra.id, chandra.id, __import__("datetime").date(1935, 4, 15)),
        (vijay.id, anju.id, __import__("datetime").date(1965, 2, 10)),
        (arjun.id, kavita.id, __import__("datetime").date(1998, 12, 5)),
    ]
    for s1_id, s2_id, m_date in marriages:
        db.add(Marriage(spouse_1_id=s1_id, spouse_2_id=s2_id, marriage_date=m_date, status=MarriageStatus.ACTIVE))
    await db.flush()

    print(f"[Seed] Singh family tree seeded: {len(parent_child)} relationships, {len(marriages)} marriages")


async def seed_singh_heritage_assets(db: AsyncSession, family_id: uuid.UUID) -> None:
    # Reuse existing categories if available
    existing = await db.execute(select(HeritageCategory))
    cats = {c.name: c for c in existing.scalars().all()}
    cat_photo = cats.get("Photographs") or HeritageCategory(id=uuid.uuid4(), name="Photographs-raj", slug="photographs-raj", description="Family photographs")
    cat_festival = cats.get("Festivals & Rituals") or HeritageCategory(id=uuid.uuid4(), name="Festivals & Rituals", slug="festivals-raj", description="Rajasthani festivals and ceremonies")
    cat_art = cats.get("Arts & Crafts") or HeritageCategory(id=uuid.uuid4(), name="Arts & Crafts", slug="arts-crafts-raj", description="Traditional Rajasthani arts and crafts")
    for c in [cat_photo, cat_festival, cat_art]:
        if c not in cats.values():
            db.add(c)

    existing_tags = await db.execute(select(HeritageTag))
    tag_map = {t.name: t for t in existing_tags.scalars().all()}
    tag_raj = tag_map.get("rajasthani")
    if not tag_raj:
        tag_raj = HeritageTag(id=uuid.uuid4(), name="rajasthani", slug="rajasthani")
        db.add(tag_raj)
    tag_puppet = tag_map.get("puppetry")
    if not tag_puppet:
        tag_puppet = HeritageTag(id=uuid.uuid4(), name="puppetry", slug="puppetry")
        db.add(tag_puppet)
    tag_wedding = tag_map.get("wedding-raj")
    if not tag_wedding:
        tag_wedding = HeritageTag(id=uuid.uuid4(), name="wedding-raj", slug="wedding-raj")
        db.add(tag_wedding)
    await db.flush()

    assets_data = [
        {"asset_code": "SING-PHOTO-001", "title": "Bhupendra Singh in Army Uniform, 1945", "slug": "bhupendra-army-uniform", "summary": "Studio portrait in British Indian Army uniform", "heritage_type": "tangible", "category": cat_photo, "tags": [tag_raj]},
        {"asset_code": "SING-ART-001", "title": "Chandra Kaur's Kathputli Puppet Collection", "slug": "chandra-kathputli-collection", "summary": "Handcrafted string puppets representing Rajput royalty", "heritage_type": "intangible", "category": cat_art, "tags": [tag_raj, tag_puppet]},
        {"asset_code": "SING-PHOTO-002", "title": "Vijay Singh's Wedding, 1965", "slug": "vijay-wedding-1965", "summary": "Traditional Rajasthani wedding ceremony in Jaipur", "heritage_type": "tangible", "category": cat_photo, "tags": [tag_raj, tag_wedding]},
        {"asset_code": "SING-PHOTO-003", "title": "Gangaur Procession at Jaipur Palace", "slug": "gangaur-procession-jaipur", "summary": "Women carrying decorated pots during Gangaur festival", "heritage_type": "intangible", "category": cat_festival, "tags": [tag_raj]},
        {"asset_code": "SING-ART-002", "title": "Anju's Gota Patti Embroidered Lehenga", "slug": "anju-gota-patti-lehenga", "summary": "Bridal lehenga with intricate gold ribbon embroidery", "heritage_type": "tangible", "category": cat_art, "tags": [tag_raj, tag_wedding]},
    ]
    for ad in assets_data:
        asset = HeritageAsset(
            id=uuid.uuid4(), asset_code=ad["asset_code"], title=ad["title"], slug=ad["slug"],
            summary=ad["summary"], heritage_type=ad["heritage_type"], status="published",
            preservation_status="intact", visibility_level="public", verification_status="verified",
            family_id=family_id, category_id=ad["category"].id, created_by="seed",
        )
        db.add(asset)
        await db.flush()
        for t in ad["tags"]:
            await db.execute(asset_tags.insert().values(asset_id=asset.id, tag_id=t.id))
    await db.flush()

    album = FamilyAlbum(id=uuid.uuid4(), family_id=family_id, name="Singh Family Archives",
                        description="Historical photographs and artifacts of the Singh family",
                        album_type="general", year=1945, created_by="seed")
    db.add(album)
    await db.flush()

    all_assets = (await db.execute(select(HeritageAsset).where(HeritageAsset.family_id == family_id))).scalars().all()
    for i, asset in enumerate(all_assets):
        db.add(AlbumItem(id=uuid.uuid4(), album_id=album.id, item_type="heritage_asset",
                         item_id=asset.id, caption=asset.title, sort_order=i))
    await db.flush()
    print(f"[Seed] Singh family heritage: {len(assets_data)} assets, 1 album with {len(all_assets)} items")


async def seed_demo_data():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        try:
            # Seed roles and permissions if not present
            existing_roles = (await db.execute(select(Role).limit(1))).scalars().first()
            if not existing_roles:
                print("[Seed] Seeding default roles and permissions...")
                permissions_seed = [
                    ("user.read", "Read user profile information"),
                    ("user.create", "Create new users"),
                    ("user.update", "Update user profile details"),
                    ("user.delete", "Perform soft or hard delete of user accounts"),
                    ("heritage.read", "Explore monument and intangible registry entries"),
                    ("heritage.create", "Propose or register new heritage assets"),
                    ("heritage.update", "Edit details of active heritage profiles"),
                    ("heritage.delete", "Delete registry entries"),
                    ("contribution.read", "View contribution status and details"),
                    ("contribution.create", "Submit contributions"),
                    ("contribution.update", "Modify draft contributions"),
                    ("contribution.delete", "Revoke submitted contributions"),
                    ("media.read", "View or retrieve media assets"),
                    ("media.create", "Request upload paths and submit media attachments"),
                    ("media.update", "Update file titles and tags"),
                    ("media.delete", "Delete uploaded media files"),
                    ("admin.access", "Access administrative dashboards and system metrics")
                ]
                perm_objs = {}
                for name, desc in permissions_seed:
                    p = Permission(id=uuid.uuid4(), name=name, description=desc)
                    db.add(p)
                    perm_objs[name] = p
                roles_seed = [
                    ("Guest", "Default unauthenticated or guest scope", None),
                    ("Visitor", "Standard registered viewer", "Guest"),
                    ("Contributor", "Users permitted to upload and propose contributions", "Visitor"),
                    ("Researcher", "Verified academics and heritage field researchers", "Contributor"),
                    ("Moderator", "Regional moderation group members", "Researcher"),
                    ("SiteAdministrator", "Heritage monument managers and local leads", "Moderator"),
                    ("PlatformAdministrator", "System administrators and engineering staff", "SiteAdministrator"),
                    ("SuperAdministrator", "Full system platform root owner", "PlatformAdministrator")
                ]
                role_objs = {}
                for role_name, desc, parent_name in roles_seed:
                    parent_role = role_objs.get(parent_name) if parent_name else None
                    r = Role(id=uuid.uuid4(), name=role_name, description=desc, parent_role_id=parent_role.id if parent_role else None)
                    db.add(r)
                    role_objs[role_name] = r
                await db.flush()
                role_perm_mappings = {
                    "Guest": ["heritage.read", "media.read"],
                    "Visitor": ["heritage.read", "media.read", "user.read", "user.update"],
                    "Contributor": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update"],
                    "Researcher": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update", "heritage.create"],
                    "Moderator": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update", "heritage.create", "contribution.delete", "media.delete"],
                    "SiteAdministrator": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update", "heritage.create", "contribution.delete", "media.delete", "heritage.update", "heritage.delete"],
                    "PlatformAdministrator": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update", "heritage.create", "contribution.delete", "media.delete", "heritage.update", "heritage.delete", "user.create", "user.update", "user.delete", "admin.access"],
                    "SuperAdministrator": ["heritage.read", "media.read", "user.read", "user.update", "contribution.create", "contribution.read", "contribution.update", "media.create", "media.update", "heritage.create", "contribution.delete", "media.delete", "heritage.update", "heritage.delete", "user.create", "user.update", "user.delete", "admin.access"]
                }
                for r_name, p_names in role_perm_mappings.items():
                    r_obj = role_objs[r_name]
                    seen = set()
                    for p_name in p_names:
                        if p_name not in seen:
                            seen.add(p_name)
                            p_obj = perm_objs[p_name]
                            await db.execute(role_permissions.insert().values(role_id=r_obj.id, permission_id=p_obj.id))
                await db.flush()
                print("[Seed] Roles and permissions seeded.")
            
            user = await get_or_create_demo_user(db)
            print(f"[Seed] Demo user: {user.id}")

            patel_family_id = await seed_patel_family(db, user.id)
            print(f"[Seed] Patel family seeded: {patel_family_id}")

            await seed_patel_family_tree(db, patel_family_id)

            await seed_patel_heritage_assets(db, patel_family_id)

            # Link Demo User to Amit Patel and set onboarding completed
            amit_id = uuid.UUID("00000001-0000-0000-0000-000000000020")
            user.linked_person_id = amit_id
            user.onboarding_completed = True
            user.joined_family_at = datetime.now(timezone.utc)
            user.active_family_id = patel_family_id

            # Add Demo User as a family member with approval
            member = FamilyMember(
                id=uuid.uuid4(),
                family_id=patel_family_id,
                user_id=user.id,
                person_id=amit_id,
                first_name="Amit",
                last_name="Patel",
                relationship_type="self",
                birth_year=1978,
                generation=3,
                biography="Demo user linked to Amit Patel",
                verification_status="verified",
                approved_by=user.id,
                approved_at=datetime.now(timezone.utc),
            )
            db.add(member)

            # Singh family
            singh_family_id = await seed_singh_family(db, user.id)
            print(f"[Seed] Singh family seeded: {singh_family_id}")

            await seed_singh_family_tree(db, singh_family_id)

            await seed_singh_heritage_assets(db, singh_family_id)

            await db.commit()
            print("[Seed] Demo data seeded successfully!")
        except Exception as e:
            await db.rollback()
            print(f"[Seed] Error: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(seed_demo_data())
