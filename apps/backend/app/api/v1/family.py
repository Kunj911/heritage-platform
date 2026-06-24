from fastapi import APIRouter, Depends, status, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.family import FamilyMigration, FamilyRecipe, FamilyMember
from app.schemas.family import (
    FamilyCreate,
    FamilyUpdate,
    FamilyResponse,
    FamilyMemberCreate,
    FamilyMemberResponse,
    FamilyMigrationCreate,
    FamilyMigrationUpdate,
    FamilyMigrationResponse,
    FamilyRecipeCreate,
    FamilyRecipeUpdate,
    FamilyRecipeResponse,
    FamilyOccupationCreate,
    FamilyOccupationResponse,
)
from app.services.family import (
    CreateFamilyService,
    GetFamilyService,
    UpdateFamilyService,
    DeleteFamilyService,
    AddFamilyMemberService,
    GetFamilyMembersService,
    AddFamilyMigrationService,
    GetFamilyMigrationsService,
    UpdateFamilyMigrationService,
    DeleteFamilyMigrationService,
    AddFamilyRecipeService,
    GetFamilyRecipesService,
    UpdateFamilyRecipeService,
    DeleteFamilyRecipeService,
    AddFamilyOccupationService,
    GetFamilyOccupationsService,
)
from app.api.dependencies import require_permission, get_current_user
from app.models.auth import User
from app.models.family_tree import Person
from app.services.viewer_relationships import ViewerRelationshipService

router = APIRouter(tags=["Family"])


async def _enrich_creator_relationship(
    response_obj: dict,
    creator_user_id: Optional[UUID],
    family_id: UUID,
    viewer_id: UUID,
    db: AsyncSession,
) -> dict:
    """Add created_by_relationship to recipe/migration responses."""
    if not creator_user_id:
        return response_obj
    person_res = await db.execute(
        select(Person).where(Person.user_id == creator_user_id, Person.family_id == family_id)
    )
    person = person_res.scalars().first()
    if not person:
        return response_obj
    viewer_svc = ViewerRelationshipService(db)
    rel = await viewer_svc.get_relationship(viewer_id, person.id, family_id)
    if rel:
        response_obj["created_by_relationship"] = rel.get("relationship")
    return response_obj


# Families
@router.post("/families", response_model=FamilyResponse, status_code=status.HTTP_201_CREATED)
async def create_family(
    payload: FamilyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> FamilyResponse:
    service = CreateFamilyService(db)
    family = await service.create_family(payload=payload, user_id=current_user.id)
    return FamilyResponse.model_validate(family)


@router.get("/families", response_model=list[FamilyResponse], status_code=status.HTTP_200_OK)
async def list_families(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[FamilyResponse]:
    service = GetFamilyService(db)
    families = await service.list_user_families(user_id=current_user.id)
    return [FamilyResponse.model_validate(f) for f in families]


@router.get("/families/{id}", response_model=FamilyResponse, status_code=status.HTTP_200_OK)
async def get_family(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> FamilyResponse:
    service = GetFamilyService(db)
    family = await service.get_family(family_id=id)
    return FamilyResponse.model_validate(family)


@router.patch("/families/{id}", response_model=FamilyResponse, status_code=status.HTTP_200_OK)
async def update_family(
    id: UUID,
    payload: FamilyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.update"))
) -> FamilyResponse:
    service = UpdateFamilyService(db)
    family = await service.update_family(family_id=id, payload=payload)
    return FamilyResponse.model_validate(family)


@router.delete("/families/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_family(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.delete"))
) -> Response:
    service = DeleteFamilyService(db)
    await service.delete_family(family_id=id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Family Members
@router.post("/families/{id}/members", response_model=FamilyMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_family_member(
    id: UUID,
    payload: FamilyMemberCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> FamilyMemberResponse:
    service = AddFamilyMemberService(db)
    member = await service.add_member(family_id=id, payload=payload)
    return FamilyMemberResponse.model_validate(member)


@router.get("/families/{id}/members", response_model=list[FamilyMemberResponse], status_code=status.HTTP_200_OK)
async def list_family_members(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[FamilyMemberResponse]:
    service = GetFamilyMembersService(db)
    members = await service.get_members(family_id=id)
    return [FamilyMemberResponse.model_validate(m) for m in members]


# Family Migrations
@router.post("/families/{id}/migrations", response_model=FamilyMigrationResponse, status_code=status.HTTP_201_CREATED)
async def add_family_migration(
    id: UUID,
    payload: FamilyMigrationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> FamilyMigrationResponse:
    service = AddFamilyMigrationService(db)
    migration = await service.add_migration(family_id=id, payload=payload, actor=current_user.email)
    return FamilyMigrationResponse.model_validate(migration)


@router.get("/families/{id}/migrations", response_model=list[FamilyMigrationResponse], status_code=status.HTTP_200_OK)
async def list_family_migrations(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[FamilyMigrationResponse]:
    service = GetFamilyMigrationsService(db)
    migrations = await service.get_migrations(family_id=id)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, id)
    results = []
    for m in migrations:
        resp = FamilyMigrationResponse.model_validate(m)
        if viewer_person and m.person_id and m.person_id != viewer_person.id:
            rel = await viewer_svc.get_relationship(viewer_person.id, m.person_id, id)
            if rel:
                resp.created_by_relationship = rel.get("relationship")
        results.append(resp)
    return results


# Family Recipes (nested under family)
@router.post("/families/{id}/recipes", response_model=FamilyRecipeResponse, status_code=status.HTTP_201_CREATED)
async def add_family_recipe(
    id: UUID,
    payload: FamilyRecipeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> FamilyRecipeResponse:
    service = AddFamilyRecipeService(db)
    recipe = await service.add_recipe(family_id=id, payload=payload)
    return FamilyRecipeResponse.model_validate(recipe)


@router.get("/families/{id}/recipes", response_model=list[FamilyRecipeResponse], status_code=status.HTTP_200_OK)
async def list_family_recipes(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[FamilyRecipeResponse]:
    service = GetFamilyRecipesService(db)
    recipes = await service.get_recipes(family_id=id)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, id)
    results = []
    for r in recipes:
        resp = FamilyRecipeResponse.model_validate(r)
        if viewer_person and r.created_by_member_id:
            fm_res = await db.execute(select(FamilyMember).where(FamilyMember.id == r.created_by_member_id))
            fm = fm_res.scalars().first()
            if fm and fm.user_id:
                p_res = await db.execute(
                    select(Person).where(Person.user_id == fm.user_id, Person.family_id == id)
                )
                p = p_res.scalars().first()
                if p and p.id != viewer_person.id:
                    rel = await viewer_svc.get_relationship(viewer_person.id, p.id, id)
                    if rel:
                        resp.created_by_relationship = rel.get("relationship")
        results.append(resp)
    return results


# ---- Top-level Recipe CRUD ----

@router.get("/recipes", response_model=list[FamilyRecipeResponse], status_code=status.HTTP_200_OK)
async def list_all_recipes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("recipe.read"))
) -> list[FamilyRecipeResponse]:
    query = await db.execute(select(FamilyRecipe).order_by(FamilyRecipe.created_at.desc()))
    recipes = query.scalars().all()
    return [FamilyRecipeResponse.model_validate(r) for r in recipes]


@router.get("/recipes/{id}", response_model=FamilyRecipeResponse, status_code=status.HTTP_200_OK)
async def get_recipe(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("recipe.read"))
) -> FamilyRecipeResponse:
    service = GetFamilyRecipesService(db)
    recipe = await service.get_recipe(recipe_id=id)
    resp = FamilyRecipeResponse.model_validate(recipe)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, recipe.family_id)
    if viewer_person and recipe.created_by_member_id:
        fm_res = await db.execute(select(FamilyMember).where(FamilyMember.id == recipe.created_by_member_id))
        fm = fm_res.scalars().first()
        if fm and fm.user_id:
            p_res = await db.execute(
                select(Person).where(Person.user_id == fm.user_id, Person.family_id == recipe.family_id)
            )
            p = p_res.scalars().first()
            if p and p.id != viewer_person.id:
                rel = await viewer_svc.get_relationship(viewer_person.id, p.id, recipe.family_id)
                if rel:
                    resp.created_by_relationship = rel.get("relationship")
    return resp


@router.post("/recipes", response_model=FamilyRecipeResponse, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    payload: FamilyRecipeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("recipe.create"))
) -> FamilyRecipeResponse:
    from app.services.family import AddFamilyRecipeService
    service = AddFamilyRecipeService(db)
    recipe = await service.add_recipe(family_id=payload.family_id, payload=payload)
    return FamilyRecipeResponse.model_validate(recipe)


@router.put("/recipes/{id}", response_model=FamilyRecipeResponse, status_code=status.HTTP_200_OK)
async def update_recipe(
    id: UUID,
    payload: FamilyRecipeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("recipe.update"))
) -> FamilyRecipeResponse:
    service = UpdateFamilyRecipeService(db)
    recipe = await service.update_recipe(recipe_id=id, payload=payload)
    return FamilyRecipeResponse.model_validate(recipe)


@router.delete("/recipes/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipe(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("recipe.delete"))
) -> Response:
    service = DeleteFamilyRecipeService(db)
    await service.delete_recipe(recipe_id=id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Top-level Migration CRUD ----

@router.get("/migrations", response_model=list[FamilyMigrationResponse], status_code=status.HTTP_200_OK)
async def list_all_migrations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("migration.read"))
) -> list[FamilyMigrationResponse]:
    query = await db.execute(select(FamilyMigration).order_by(FamilyMigration.year))
    migrations = query.scalars().all()
    return [FamilyMigrationResponse.model_validate(m) for m in migrations]


@router.get("/migrations/{id}", response_model=FamilyMigrationResponse, status_code=status.HTTP_200_OK)
async def get_migration(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("migration.read"))
) -> FamilyMigrationResponse:
    service = GetFamilyMigrationsService(db)
    migration = await service.get_migration(migration_id=id)
    resp = FamilyMigrationResponse.model_validate(migration)
    viewer_svc = ViewerRelationshipService(db)
    viewer_person = await viewer_svc.resolve_viewer_person(current_user.id, migration.family_id)
    if viewer_person and migration.person_id and migration.person_id != viewer_person.id:
        rel = await viewer_svc.get_relationship(viewer_person.id, migration.person_id, migration.family_id)
        if rel:
            resp.created_by_relationship = rel.get("relationship")
    return resp


@router.put("/migrations/{id}", response_model=FamilyMigrationResponse, status_code=status.HTTP_200_OK)
async def update_migration(
    id: UUID,
    payload: FamilyMigrationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("migration.update"))
) -> FamilyMigrationResponse:
    service = UpdateFamilyMigrationService(db)
    migration = await service.update_migration(migration_id=id, payload=payload)
    return FamilyMigrationResponse.model_validate(migration)


@router.delete("/migrations/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_migration(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("migration.delete"))
) -> Response:
    service = DeleteFamilyMigrationService(db)
    await service.delete_migration(migration_id=id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Family Occupations
@router.post("/families/{id}/occupations", response_model=FamilyOccupationResponse, status_code=status.HTTP_201_CREATED)
async def add_family_occupation(
    id: UUID,
    payload: FamilyOccupationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.create"))
) -> FamilyOccupationResponse:
    service = AddFamilyOccupationService(db)
    occupation = await service.add_occupation(family_id=id, payload=payload)
    return FamilyOccupationResponse.model_validate(occupation)


@router.get("/families/{id}/occupations", response_model=list[FamilyOccupationResponse], status_code=status.HTTP_200_OK)
async def list_family_occupations(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("heritage.read"))
) -> list[FamilyOccupationResponse]:
    service = GetFamilyOccupationsService(db)
    occupations = await service.get_occupations(family_id=id)
    return [FamilyOccupationResponse.model_validate(o) for o in occupations]
