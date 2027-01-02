import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class DomainItem(BaseModel):
    id: uuid.UUID
    code: str
    name: str
    description: str | None
    is_active: bool
    question_count: int


class QuestionCreateRequest(BaseModel):
    domain_id: uuid.UUID
    prompt: str = Field(..., min_length=10, max_length=1000)
    options: list[str] = Field(..., min_length=4, max_length=4)
    correct_option_index: int = Field(..., ge=0, le=3)
    difficulty: int = Field(..., ge=1, le=3)
    time_limit_seconds: int = Field(default=60, ge=15, le=300)
    explanation: str | None = Field(default=None, max_length=1000)

    @field_validator("prompt")
    @classmethod
    def clean_prompt(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 10:
            raise ValueError("Prompt must be at least 10 characters")
        return cleaned

    @field_validator("options")
    @classmethod
    def clean_options(cls, v: list[str]) -> list[str]:
        cleaned = [opt.strip() for opt in v]
        if any(not opt for opt in cleaned):
            raise ValueError("All 4 options must be non-empty")
        return cleaned


class QuestionUpdateRequest(BaseModel):
    domain_id: uuid.UUID | None = None
    prompt: str | None = Field(default=None, min_length=10, max_length=1000)
    options: list[str] | None = Field(default=None, min_length=4, max_length=4)
    correct_option_index: int | None = Field(default=None, ge=0, le=3)
    difficulty: int | None = Field(default=None, ge=1, le=3)
    time_limit_seconds: int | None = Field(default=None, ge=15, le=300)
    explanation: str | None = Field(default=None, max_length=1000)
    is_active: bool | None = None

    @field_validator("options")
    @classmethod
    def clean_options(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return None
        cleaned = [opt.strip() for opt in v]
        if any(not opt for opt in cleaned):
            raise ValueError("All 4 options must be non-empty")
        return cleaned


class AdminQuestionResponse(BaseModel):
    id: uuid.UUID
    domain_id: uuid.UUID
    domain_code: str
    domain_name: str
    prompt: str
    options: list[str]
    correct_option_index: int
    difficulty: int
    time_limit_seconds: int
    explanation: str | None
    is_active: bool


class PlatformAnalyticsResponse(BaseModel):
    total_users: int
    total_students: int
    total_sessions: int
    completed_sessions: int
    active_questions: int
    avg_cognitive_index: float | None
    avg_accuracy_percent: float | None
    tier_distribution: dict[str, int]
    cluster_distribution: dict[str, int]
    model_metrics: dict[str, Any]


class AdminStudentItem(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    is_active: bool
    created_at: datetime | None = None
    total_sessions: int
    completed_sessions: int
    completed_lessons: int
    total_lessons: int
    avg_accuracy_percent: float | None = None
    latest_cognitive_index: float | None = None
    latest_tier: str | None = None
    latest_persona: str | None = None
    latest_session_id: uuid.UUID | None = None
    last_active_at: datetime | None = None


class AdminSessionLogItem(BaseModel):
    session_id: uuid.UUID
    user_id: uuid.UUID
    student_name: str
    student_email: str
    mode: str
    target_topic_name: str | None = None
    status: str
    answered_questions: int
    total_questions: int
    accuracy_percent: float | None = None
    avg_response_time_ms: int | None = None
    cognitive_index: float | None = None
    predicted_tier: str | None = None
    behavior_cluster: str | None = None
    started_at: datetime
    completed_at: datetime | None = None