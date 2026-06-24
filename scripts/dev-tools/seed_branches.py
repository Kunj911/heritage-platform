"""Seed family branches for existing families."""
import asyncio, uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.family_branch import FamilyBranch
from sqlalchemy.future import select


async def seed_branches():
    async with AsyncSessionLocal() as db:
        families = await db.execute(select(FamilyBranch.family_id).distinct())
        existing = {r[0] for r in families.fetchall()}

        # Find all families
        from app.models.family import Family
        result = await db.execute(select(Family))
        all_families = result.scalars().all()

        branches_by_family = {
            "Patel Family": ["Main Branch", "Bade Dada's Family", "Chhote Dada's Family"],
        }

        for family in all_families:
            if family.id in existing:
                print(f"[Branches] Family {family.name} already has branches, skipping")
                continue
            bnames = branches_by_family.get(family.name, ["Main Branch"])
            for bname in bnames:
                db.add(FamilyBranch(
                    id=uuid.uuid4(),
                    family_id=family.id,
                    branch_name=bname,
                ))
            print(f"[Branches] Seeded {len(bnames)} branches for {family.name}")

        await db.commit()
        print("[Branches] Done!")


if __name__ == "__main__":
    asyncio.run(seed_branches())
