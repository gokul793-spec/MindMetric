import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AssessmentSession(Base):
    __tablename__ = "assessment_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'completed', 'abandoned')",
            name="ck_assessment_sessions_status",
        ),
        CheckConstraint(
            "mode IN ('adaptive', 'diagnostic', 'topic_practice')",
            name="ck_assessment_sessions_mode",
        ),
        CheckConstraint(
            "total_questions > 0",
            name="ck_assessment_sessions_total_questions_positive",
        ),
        CheckConstraint(
            "current_difficulty BETWEEN 1 AND 3",
            name="ck_assessment_sessions_current_difficulty",
        ),
    )

    current_theta: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(20), default="in_progress", nullable=False, index=True
    )
    mode: Mapped[str] = mapped_column(
        String(30), default="adaptive", nullable=False
    )
    target_topic_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("topics.id", ondelete="SET NULL"),
        nullable=True,
    )
    total_questions: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    current_difficulty: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    current_question_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="SET NULL"),
        nullable=True,
    )
    overall_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    accuracy_percent: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_response_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    responses: Mapped[list["SessionResponse"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    domain_scores: Mapped[list["DomainScore"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    target_topic = relationship("Topic")


class SessionResponse(Base):
    __tablename__ = "session_responses"
    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "question_id",
            name="uq_session_responses_session_question",
        ),
        UniqueConstraint(
            "session_id",
            "question_order",
            name="uq_session_responses_session_order",
        ),
        CheckConstraint(
            "selected_option_index IS NULL OR selected_option_index BETWEEN 0 AND 3",
            name="ck_session_responses_selected_option",
        ),
        CheckConstraint(
            "difficulty_at_attempt BETWEEN 1 AND 3",
            name="ck_session_responses_difficulty",
        ),
        CheckConstraint(
            "response_time_ms >= 0",
            name="ck_session_responses_time_non_negative",
        ),
    )

    theta_after: Mapped[float | None] = mapped_column(Float, nullable=True)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("assessment_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    question_order: Mapped[int] = mapped_column(Integer, nullable=False)
    selected_option_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    difficulty_at_attempt: Mapped[int] = mapped_column(Integer, nullable=False)
    response_time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    answered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    session: Mapped["AssessmentSession"] = relationship(back_populates="responses")
    question = relationship("Question")


class DomainScore(Base):
    __tablename__ = "domain_scores"
    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "domain_id",
            name="uq_domain_scores_session_domain",
        ),
        CheckConstraint(
            "questions_answered >= 0",
            name="ck_domain_scores_questions_non_negative",
        ),
        CheckConstraint(
            "correct_answers >= 0",
            name="ck_domain_scores_correct_non_negative",
        ),
        CheckConstraint(
            "avg_response_time_ms >= 0",
            name="ck_domain_scores_time_non_negative",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("assessment_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    domain_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cognitive_domains.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    questions_answered: Mapped[int] = mapped_column(Integer, nullable=False)
    correct_answers: Mapped[int] = mapped_column(Integer, nullable=False)
    normalized_score: Mapped[float] = mapped_column(Float, nullable=False)
    avg_response_time_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    session: Mapped["AssessmentSession"] = relationship(back_populates="domain_scores")
    domain = relationship("CognitiveDomain")