"""SQLAlchemy models for CropGuard."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import BigInteger, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all models."""
    pass


class User(Base):
    """Telegram user model."""

    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    diagnoses: Mapped[list["Diagnosis"]] = relationship(
        "Diagnosis", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User telegram_id={self.telegram_id} language={self.language}>"


class Diagnosis(Base):
    """Diagnosis record stored after image analysis."""

    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"), index=True, nullable=False
    )
    image_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    crop: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    top_diagnosis: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    raw_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    model_version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    user: Mapped["User"] = relationship("User", back_populates="diagnoses")
    feedbacks: Mapped[list["Feedback"]] = relationship(
        "Feedback", back_populates="diagnosis", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Diagnosis id={self.id} crop={self.crop} top={self.top_diagnosis}>"


class Feedback(Base):
    """User feedback for a diagnosis."""

    __tablename__ = "feedbacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    diagnosis_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("diagnoses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    rating: Mapped[str] = mapped_column(String(50), nullable=False)  # helpful, not_correct
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    correct_label: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    diagnosis: Mapped["Diagnosis"] = relationship("Diagnosis", back_populates="feedbacks")

    def __repr__(self) -> str:
        return f"<Feedback id={self.id} diagnosis_id={self.diagnosis_id} rating={self.rating}>"
