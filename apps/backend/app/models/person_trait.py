import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Text, ForeignKey, DateTime, Uuid, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class PersonTrait(Base):
    __tablename__ = "person_traits"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    person_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("persons.id", ondelete="CASCADE"), nullable=False
    )
    trait_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    trait_value: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        Index("ix_person_traits_person_id", "person_id"),
        Index("ix_person_traits_type", "trait_type"),
    )
