import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MLPrediction(Base):
    __tablename__ = "ml_predictions"
    __table_args__ = (
        CheckConstraint(
            "predicted_tier IN ('Mastery', 'Proficient', 'Developing', 'Needs Support')",
            name="ck_ml_predictions_tier",
        ),
        CheckConstraint(
            "behavior_cluster IN ('Rapid Strategist', 'Methodical Analyst', 'Impulsive Guesser', 'High-Latency Learner')",
            name="ck_ml_predictions_cluster",
        ),
        CheckConstraint(
            "confidence_score >= 0.0 AND confidence_score <= 1.0",
            name="ck_ml_predictions_confidence_range",
        ),
        CheckConstraint(
            "cognitive_index >= 0.0 AND cognitive_index <= 100.0",
            name="ck_ml_predictions_cognitive_index_range",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("assessment_sessions.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    predicted_tier: Mapped[str] = mapped_column(String(30), nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    behavior_cluster: Mapped[str] = mapped_column(String(40), nullable=False)
    estimated_ability_theta: Mapped[float] = mapped_column(Float, nullable=False)
    cognitive_index: Mapped[float] = mapped_column(Float, nullable=False)
    tier_probabilities: Mapped[dict[str, float]] = mapped_column(JSONB, nullable=False)
    feature_snapshot: Mapped[dict[str, float]] = mapped_column(JSONB, nullable=False)
    feature_importances: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False
    )
    recommendations: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    model_version: Mapped[str] = mapped_column(
        String(30), default="v1.0.0", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    session = relationship("AssessmentSession")