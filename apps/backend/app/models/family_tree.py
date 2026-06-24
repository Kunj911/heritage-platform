import uuid
from datetime import datetime, timezone, date
from typing import Optional
from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Text, Index, Uuid, Date, Integer, Enum as SAEnum,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base
import enum


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ParentRelationshipType(str, enum.Enum):
    BIOLOGICAL = "biological"
    ADOPTIVE = "adoptive"
    STEP = "step"
    GUARDIAN = "guardian"


class MarriageStatus(str, enum.Enum):
    ACTIVE = "active"
    DIVORCED = "divorced"
    SEPARATED = "separated"
    WIDOWED = "widowed"


class Person(Base):
    __tablename__ = "persons"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("families.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    last_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    nickname: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    gender: Mapped[Gender] = mapped_column(SAEnum(Gender), nullable=False)

    date_of_birth: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    date_of_death: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    living_status: Mapped[bool] = mapped_column(Boolean, default=True)

    birth_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    death_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    birth_place: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    death_place: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    native_village: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    biography: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    family = relationship("Family", backref="persons")

    parent_relationships = relationship(
        "Relationship",
        foreign_keys="Relationship.child_id",
        back_populates="child",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    child_relationships = relationship(
        "Relationship",
        foreign_keys="Relationship.parent_id",
        back_populates="parent",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    marriages_as_spouse_1 = relationship(
        "Marriage",
        foreign_keys="Marriage.spouse_1_id",
        back_populates="spouse_1",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    marriages_as_spouse_2 = relationship(
        "Marriage",
        foreign_keys="Marriage.spouse_2_id",
        back_populates="spouse_2",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_persons_family_id", "family_id"),
    )


class Relationship(Base):
    __tablename__ = "relationships"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    parent_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("persons.id", ondelete="CASCADE"), nullable=False
    )
    child_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("persons.id", ondelete="CASCADE"), nullable=False
    )
    relationship_type: Mapped[ParentRelationshipType] = mapped_column(
        SAEnum(ParentRelationshipType), nullable=False, default=ParentRelationshipType.BIOLOGICAL
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    parent = relationship("Person", foreign_keys=[parent_id], back_populates="child_relationships")
    child = relationship("Person", foreign_keys=[child_id], back_populates="parent_relationships")

    __table_args__ = (
        Index("ix_relationships_parent_id", "parent_id"),
        Index("ix_relationships_child_id", "child_id"),
    )


class Marriage(Base):
    __tablename__ = "marriages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    spouse_1_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("persons.id", ondelete="CASCADE"), nullable=False
    )
    spouse_2_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("persons.id", ondelete="CASCADE"), nullable=False
    )
    marriage_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    divorce_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[MarriageStatus] = mapped_column(
        SAEnum(MarriageStatus), nullable=False, default=MarriageStatus.ACTIVE
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    spouse_1 = relationship("Person", foreign_keys=[spouse_1_id], back_populates="marriages_as_spouse_1")
    spouse_2 = relationship("Person", foreign_keys=[spouse_2_id], back_populates="marriages_as_spouse_2")

    __table_args__ = (
        Index("ix_marriages_spouse_1_id", "spouse_1_id"),
        Index("ix_marriages_spouse_2_id", "spouse_2_id"),
    )
