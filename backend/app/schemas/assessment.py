import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SessionStartRequest(BaseModel):
    mode: str | None = None
    target_topic_id: uuid.UUID | None = None
    total_questions: int | None = Field(default=None, ge=3, le=20)


class QuestionPayload(BaseModel):
    id: uuid.UUID
    domain_id: uuid.UUID
    domain_code: str
    domain_name: str
    topic_id: uuid.UUID | None = None
    topic_name: str | None = None
    prompt: str
    options: list[str]
    difficulty: int
    time_limit_seconds: int


class SessionStartResponse(BaseModel):
    session_id: uuid.UUID
    status: str
    mode: str
    target_topic_id: uuid.UUID | None = None
    target_topic_name: str | None = None
    total_questions: int
    current_question_number: int
    current_difficulty: int
    current_theta: float
    question: QuestionPayload


class SubmitAnswerRequest(BaseModel):
    question_id: uuid.UUID
    selected_option_index: int | None = Field(default=None, ge=0, le=3)
    response_time_ms: int = Field(..., ge=0, le=600_000)


class AdaptiveDecision(BaseModel):
    next_difficulty: int
    predicted_probabilities: dict[int, float]
    next_domain_code: str


class SubmitAnswerResponse(BaseModel):
    session_id: uuid.UUID
    question_order: int
    total_questions: int
    is_correct: bool
    correct_option_index: int
    explanation: str | None
    theta_after: float
    completed: bool
    adaptive_decision: AdaptiveDecision | None = None
    next_question: QuestionPayload | None = None


class DomainScoreItem(BaseModel):
    domain_id: uuid.UUID
    domain_code: str
    domain_name: str
    questions_answered: int
    correct_answers: int
    normalized_score: float
    avg_response_time_ms: int


class MLPredictionPayload(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    predicted_tier: str
    confidence_score: float
    behavior_cluster: str
    estimated_ability_theta: float
    cognitive_index: float
    tier_probabilities: dict[str, float]
    feature_snapshot: dict[str, float]
    feature_importances: list[dict[str, Any]]
    recommendations: list[str]
    model_version: str


class ResponseHistoryItem(BaseModel):
    question_order: int
    domain_code: str
    domain_name: str
    topic_id: uuid.UUID | None = None
    topic_name: str | None = None
    prompt: str
    difficulty_at_attempt: int
    selected_option_index: int | None
    correct_option_index: int | None = None
    is_correct: bool
    response_time_ms: int
    theta_after: float | None = None
    explanation: str | None


class SessionReportResponse(BaseModel):
    session_id: uuid.UUID
    status: str
    mode: str
    target_topic_id: uuid.UUID | None = None
    target_topic_name: str | None = None
    total_questions: int
    overall_score: float | None
    accuracy_percent: float | None
    avg_response_time_ms: int | None
    started_at: datetime
    completed_at: datetime | None
    domain_scores: list[DomainScoreItem]
    ml_prediction: MLPredictionPayload
    responses: list[ResponseHistoryItem]


class SessionSummaryItem(BaseModel):
    session_id: uuid.UUID
    status: str
    mode: str
    target_topic_id: uuid.UUID | None = None
    target_topic_name: str | None = None
    total_questions: int
    answered_questions: int
    overall_score: float | None
    accuracy_percent: float | None
    avg_response_time_ms: int | None
    predicted_tier: str | None = None
    behavior_cluster: str | None = None
    cognitive_index: float | None = None
    started_at: datetime
    completed_at: datetime | None