import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LearningDomainResponse(BaseModel):
    id: uuid.UUID
    code: str
    name: str
    description: str
    total_topics: int = 0
    total_lessons: int = 0
    completed_lessons: int = 0

    model_config = ConfigDict(from_attributes=True)


class TopicResponse(BaseModel):
    id: uuid.UUID
    domain_id: uuid.UUID
    name: str
    description: str | None
    display_order: int
    prerequisite_topic_id: uuid.UUID | None = None
    prerequisite_topic_name: str | None = None
    total_lessons: int = 0
    completed_lessons: int = 0

    model_config = ConfigDict(from_attributes=True)


class LessonResponse(BaseModel):
    id: uuid.UUID
    topic_id: uuid.UUID
    title: str
    content: str | None = None
    resource_url: str | None
    estimated_minutes: int
    display_order: int
    is_completed: bool = False
    time_spent_seconds: int = 0

    model_config = ConfigDict(from_attributes=True)


class LessonProgressUpdate(BaseModel):
    is_completed: bool = False
    time_spent_seconds: int = Field(default=0, ge=0)


class LessonProgressResponse(BaseModel):
    lesson_id: uuid.UUID
    is_completed: bool
    time_spent_seconds: int
    completed_at: datetime | None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LearningProgressSummary(BaseModel):
    total_lessons: int
    completed_lessons: int
    completion_percentage: float
    total_time_spent_seconds: int