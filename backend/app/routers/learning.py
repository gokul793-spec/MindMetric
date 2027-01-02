import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    CognitiveDomain,
    Lesson,
    LessonProgress,
    Topic,
    User,
)
from app.schemas.learning import (
    LearningDomainResponse,
    LearningProgressSummary,
    LessonProgressResponse,
    LessonProgressUpdate,
    LessonResponse,
    TopicResponse,
)
from app.services.security import get_current_user

router = APIRouter(
    prefix="/learning",
    tags=["Student Learning"],
)


@router.get(
    "/domains",
    response_model=list[LearningDomainResponse],
)
def list_learning_domains(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    domains = (
        db.query(CognitiveDomain)
        .filter(CognitiveDomain.is_active.is_(True))
        .order_by(CognitiveDomain.name.asc())
        .all()
    )

    topic_counts = dict(
        db.query(Topic.domain_id, func.count(Topic.id))
        .filter(Topic.is_active.is_(True))
        .group_by(Topic.domain_id)
        .all()
    )

    lesson_counts = dict(
        db.query(Topic.domain_id, func.count(Lesson.id))
        .join(Lesson, Lesson.topic_id == Topic.id)
        .filter(
            Topic.is_active.is_(True),
            Lesson.is_published.is_(True),
        )
        .group_by(Topic.domain_id)
        .all()
    )

    completed_counts = dict(
        db.query(Topic.domain_id, func.count(LessonProgress.id))
        .join(Lesson, Lesson.topic_id == Topic.id)
        .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
        .filter(
            Topic.is_active.is_(True),
            Lesson.is_published.is_(True),
            LessonProgress.user_id == current_user.id,
            LessonProgress.is_completed.is_(True),
        )
        .group_by(Topic.domain_id)
        .all()
    )

    return [
        LearningDomainResponse(
            id=domain.id,
            code=domain.code,
            name=domain.name,
            description=domain.description,
            total_topics=topic_counts.get(domain.id, 0),
            total_lessons=lesson_counts.get(domain.id, 0),
            completed_lessons=completed_counts.get(domain.id, 0),
        )
        for domain in domains
    ]


@router.get(
    "/domains/{domain_id}/topics",
    response_model=list[TopicResponse],
)
def list_domain_topics(
    domain_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    domain = (
        db.query(CognitiveDomain)
        .filter(
            CognitiveDomain.id == domain_id,
            CognitiveDomain.is_active.is_(True),
        )
        .first()
    )

    if domain is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learning domain not found",
        )

    topics = (
        db.query(Topic)
        .filter(
            Topic.domain_id == domain_id,
            Topic.is_active.is_(True),
        )
        .order_by(Topic.display_order.asc(), Topic.name.asc())
        .all()
    )

    topic_ids = [t.id for t in topics]
    prereq_ids = {t.prerequisite_topic_id for t in topics if t.prerequisite_topic_id}

    prereq_names = (
        dict(db.query(Topic.id, Topic.name).filter(Topic.id.in_(prereq_ids)).all())
        if prereq_ids
        else {}
    )

    lesson_counts = (
        dict(
            db.query(Lesson.topic_id, func.count(Lesson.id))
            .filter(
                Lesson.topic_id.in_(topic_ids),
                Lesson.is_published.is_(True),
            )
            .group_by(Lesson.topic_id)
            .all()
        )
        if topic_ids
        else {}
    )

    completed_counts = (
        dict(
            db.query(Lesson.topic_id, func.count(LessonProgress.id))
            .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
            .filter(
                Lesson.topic_id.in_(topic_ids),
                Lesson.is_published.is_(True),
                LessonProgress.user_id == current_user.id,
                LessonProgress.is_completed.is_(True),
            )
            .group_by(Lesson.topic_id)
            .all()
        )
        if topic_ids
        else {}
    )

    return [
        TopicResponse(
            id=topic.id,
            domain_id=topic.domain_id,
            name=topic.name,
            description=topic.description,
            display_order=topic.display_order,
            prerequisite_topic_id=topic.prerequisite_topic_id,
            prerequisite_topic_name=prereq_names.get(topic.prerequisite_topic_id),
            total_lessons=lesson_counts.get(topic.id, 0),
            completed_lessons=completed_counts.get(topic.id, 0),
        )
        for topic in topics
    ]


@router.get(
    "/topics/{topic_id}/lessons",
    response_model=list[LessonResponse],
)
def list_topic_lessons(
    topic_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    topic = (
        db.query(Topic)
        .filter(
            Topic.id == topic_id,
            Topic.is_active.is_(True),
        )
        .first()
    )

    if topic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found",
        )

    rows = (
        db.query(Lesson, LessonProgress)
        .outerjoin(
            LessonProgress,
            (LessonProgress.lesson_id == Lesson.id)
            & (LessonProgress.user_id == current_user.id),
        )
        .filter(
            Lesson.topic_id == topic_id,
            Lesson.is_published.is_(True),
        )
        .order_by(Lesson.display_order.asc(), Lesson.title.asc())
        .all()
    )

    return [
        LessonResponse(
            id=lesson.id,
            topic_id=lesson.topic_id,
            title=lesson.title,
            content=None,
            resource_url=lesson.resource_url,
            estimated_minutes=lesson.estimated_minutes,
            display_order=lesson.display_order,
            is_completed=progress.is_completed if progress else False,
            time_spent_seconds=progress.time_spent_seconds if progress else 0,
        )
        for lesson, progress in rows
    ]


@router.get(
    "/lessons/{lesson_id}",
    response_model=LessonResponse,
)
def get_lesson(
    lesson_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = (
        db.query(Lesson)
        .join(Topic, Topic.id == Lesson.topic_id)
        .filter(
            Lesson.id == lesson_id,
            Lesson.is_published.is_(True),
            Topic.is_active.is_(True),
        )
        .first()
    )

    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Published lesson not found",
        )

    progress = (
        db.query(LessonProgress)
        .filter(
            LessonProgress.lesson_id == lesson.id,
            LessonProgress.user_id == current_user.id,
        )
        .first()
    )

    return LessonResponse(
        id=lesson.id,
        topic_id=lesson.topic_id,
        title=lesson.title,
        content=lesson.content,
        resource_url=lesson.resource_url,
        estimated_minutes=lesson.estimated_minutes,
        display_order=lesson.display_order,
        is_completed=progress.is_completed if progress else False,
        time_spent_seconds=progress.time_spent_seconds if progress else 0,
    )


@router.put(
    "/lessons/{lesson_id}/progress",
    response_model=LessonProgressResponse,
)
def update_lesson_progress(
    lesson_id: uuid.UUID,
    payload: LessonProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = (
        db.query(Lesson)
        .join(Topic, Topic.id == Lesson.topic_id)
        .filter(
            Lesson.id == lesson_id,
            Lesson.is_published.is_(True),
            Topic.is_active.is_(True),
        )
        .first()
    )

    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Published lesson not found",
        )

    if payload.time_spent_seconds < 0 or payload.time_spent_seconds > 86400:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Time spent must be between 0 and 86400 seconds",
        )

    def _apply_update(record: LessonProgress, now: datetime) -> None:
        record.time_spent_seconds = max(
            record.time_spent_seconds,
            payload.time_spent_seconds,
        )
        record.is_completed = payload.is_completed
        if payload.is_completed:
            if record.completed_at is None:
                record.completed_at = now
        else:
            record.completed_at = None

    now = datetime.now(timezone.utc)
    progress = (
        db.query(LessonProgress)
        .filter(
            LessonProgress.user_id == current_user.id,
            LessonProgress.lesson_id == lesson_id,
        )
        .with_for_update()
        .first()
    )

    if progress is None:
        progress = LessonProgress(
            user_id=current_user.id,
            lesson_id=lesson_id,
            is_completed=payload.is_completed,
            time_spent_seconds=payload.time_spent_seconds,
            completed_at=now if payload.is_completed else None,
        )
        db.add(progress)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            progress = (
                db.query(LessonProgress)
                .filter(
                    LessonProgress.user_id == current_user.id,
                    LessonProgress.lesson_id == lesson_id,
                )
                .with_for_update()
                .first()
            )
            if progress is None:
                raise
            _apply_update(progress, now)
            db.commit()
    else:
        _apply_update(progress, now)
        db.commit()

    db.refresh(progress)
    return progress


@router.get(
    "/progress",
    response_model=LearningProgressSummary,
)
def get_learning_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_lessons = (
        db.query(func.count(Lesson.id))
        .join(Topic, Topic.id == Lesson.topic_id)
        .join(
            CognitiveDomain,
            CognitiveDomain.id == Topic.domain_id,
        )
        .filter(
            Lesson.is_published.is_(True),
            Topic.is_active.is_(True),
            CognitiveDomain.is_active.is_(True),
        )
        .scalar()
        or 0
    )

    progress_rows = (
        db.query(LessonProgress)
        .join(Lesson, Lesson.id == LessonProgress.lesson_id)
        .join(Topic, Topic.id == Lesson.topic_id)
        .join(
            CognitiveDomain,
            CognitiveDomain.id == Topic.domain_id,
        )
        .filter(
            LessonProgress.user_id == current_user.id,
            Lesson.is_published.is_(True),
            Topic.is_active.is_(True),
            CognitiveDomain.is_active.is_(True),
        )
        .all()
    )

    completed_lessons = sum(
        1 for progress in progress_rows if progress.is_completed
    )

    total_time = sum(
        progress.time_spent_seconds for progress in progress_rows
    )

    completion_percentage = (
        round((completed_lessons / total_lessons) * 100, 2)
        if total_lessons > 0
        else 0.0
    )

    return LearningProgressSummary(
        total_lessons=total_lessons,
        completed_lessons=completed_lessons,
        completion_percentage=completion_percentage,
        total_time_spent_seconds=total_time,
    )