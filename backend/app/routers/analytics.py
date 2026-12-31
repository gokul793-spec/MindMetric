import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import (
    AssessmentSession,
    CognitiveDomain,
    MLPrediction,
    Question,
    User,
)
from app.schemas.admin import (
    AdminQuestionResponse,
    DomainItem,
    PlatformAnalyticsResponse,
    QuestionCreateRequest,
    QuestionUpdateRequest,
)
from app.services.ml_service import ml_service
from app.services.security import get_current_user, require_admin

router = APIRouter()


def _to_admin_question(question: Question) -> AdminQuestionResponse:
    return AdminQuestionResponse(
        id=question.id,
        domain_id=question.domain_id,
        domain_code=question.domain.code,
        domain_name=question.domain.name,
        prompt=question.prompt,
        options=question.options,
        correct_option_index=question.correct_option_index,
        difficulty=question.difficulty,
        time_limit_seconds=question.time_limit_seconds,
        explanation=question.explanation,
        is_active=question.is_active,
    )


@router.get(
    "/analytics/overview",
    response_model=PlatformAnalyticsResponse,
    tags=["Analytics"],
)
def get_platform_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_users = db.query(User).count()
    total_sessions = db.query(AssessmentSession).count()
    completed_sessions = (
        db.query(AssessmentSession)
        .filter(AssessmentSession.status == "completed")
        .count()
    )
    active_questions = (
        db.query(Question).filter(Question.is_active.is_(True)).count()
    )

    avg_ci = db.query(func.avg(MLPrediction.cognitive_index)).scalar()
    avg_acc = (
        db.query(func.avg(AssessmentSession.accuracy_percent))
        .filter(AssessmentSession.status == "completed")
        .scalar()
    )

    tier_rows = (
        db.query(MLPrediction.predicted_tier, func.count(MLPrediction.id))
        .group_by(MLPrediction.predicted_tier)
        .all()
    )
    cluster_rows = (
        db.query(MLPrediction.behavior_cluster, func.count(MLPrediction.id))
        .group_by(MLPrediction.behavior_cluster)
        .all()
    )

    return PlatformAnalyticsResponse(
        total_users=total_users,
        total_sessions=total_sessions,
        completed_sessions=completed_sessions,
        active_questions=active_questions,
        avg_cognitive_index=round(float(avg_ci), 2) if avg_ci is not None else None,
        avg_accuracy_percent=round(float(avg_acc), 2) if avg_acc is not None else None,
        tier_distribution={tier: int(count) for tier, count in tier_rows},
        cluster_distribution={cluster: int(count) for cluster, count in cluster_rows},
        model_metrics=ml_service.get_metrics(),
    )


@router.get(
    "/admin/domains",
    response_model=list[DomainItem],
    tags=["Admin"],
)
def list_domains(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    domains = db.query(CognitiveDomain).order_by(CognitiveDomain.code.asc()).all()
    counts = dict(
        db.query(Question.domain_id, func.count(Question.id))
        .filter(Question.is_active.is_(True))
        .group_by(Question.domain_id)
        .all()
    )
    return [
        DomainItem(
            id=d.id,
            code=d.code,
            name=d.name,
            description=d.description,
            is_active=d.is_active,
            question_count=int(counts.get(d.id, 0)),
        )
        for d in domains
    ]


@router.get(
    "/admin/questions",
    response_model=list[AdminQuestionResponse],
    tags=["Admin"],
)
def list_questions(
    domain_code: str | None = Query(default=None),
    difficulty: int | None = Query(default=None, ge=1, le=3),
    include_inactive: bool = Query(default=False),
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    query = db.query(Question).options(joinedload(Question.domain))
    if not include_inactive:
        query = query.filter(Question.is_active.is_(True))
    if difficulty is not None:
        query = query.filter(Question.difficulty == difficulty)
    if domain_code:
        query = query.join(CognitiveDomain).filter(
            CognitiveDomain.code == domain_code
        )

    questions = query.order_by(Question.difficulty.asc()).all()
    return [_to_admin_question(q) for q in questions]


@router.post(
    "/admin/questions",
    response_model=AdminQuestionResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Admin"],
)
def create_question(
    payload: QuestionCreateRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    domain = (
        db.query(CognitiveDomain)
        .filter(CognitiveDomain.id == payload.domain_id)
        .first()
    )
    if domain is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cognitive domain not found",
        )

    question = Question(
        domain_id=payload.domain_id,
        prompt=payload.prompt,
        options=payload.options,
        correct_option_index=payload.correct_option_index,
        difficulty=payload.difficulty,
        time_limit_seconds=payload.time_limit_seconds,
        explanation=payload.explanation,
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    question.domain = domain
    return _to_admin_question(question)


@router.put(
    "/admin/questions/{question_id}",
    response_model=AdminQuestionResponse,
    tags=["Admin"],
)
def update_question(
    question_id: uuid.UUID,
    payload: QuestionUpdateRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    question = (
        db.query(Question)
        .options(joinedload(Question.domain))
        .filter(Question.id == question_id)
        .first()
    )
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    if "domain_id" in updates:
        domain = (
            db.query(CognitiveDomain)
            .filter(CognitiveDomain.id == updates["domain_id"])
            .first()
        )
        if domain is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cognitive domain not found",
            )

    for field, value in updates.items():
        setattr(question, field, value)

    db.commit()
    db.refresh(question)
    question = (
        db.query(Question)
        .options(joinedload(Question.domain))
        .filter(Question.id == question.id)
        .first()
    )
    return _to_admin_question(question)


@router.delete(
    "/admin/questions/{question_id}",
    tags=["Admin"],
)
def deactivate_question(
    question_id: uuid.UUID,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    question = db.query(Question).filter(Question.id == question_id).first()
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    question.is_active = False
    db.commit()
    return {"message": "Question deactivated successfully", "id": str(question_id)}