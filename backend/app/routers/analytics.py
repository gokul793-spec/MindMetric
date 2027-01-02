import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app import models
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
    AdminSessionLogItem,
    AdminStudentItem,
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
    total_students = db.query(User).filter(User.role == "student").count()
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
        total_students=total_students,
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
    "/admin/students",
    response_model=list[AdminStudentItem],
    tags=["Admin"],
)
def list_students(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    students = (
        db.query(User)
        .filter(User.role == "student")
        .order_by(User.created_at.desc())
        .all()
    )

    student_ids = [s.id for s in students]

    sessions = (
        db.query(AssessmentSession)
        .filter(AssessmentSession.user_id.in_(student_ids))
        .order_by(AssessmentSession.started_at.desc())
        .all()
        if student_ids
        else []
    )

    session_ids = [s.id for s in sessions]
    predictions = {}
    if session_ids:
        pred_rows = (
            db.query(MLPrediction)
            .filter(MLPrediction.session_id.in_(session_ids))
            .all()
        )
        predictions = {p.session_id: p for p in pred_rows}

    sessions_by_user: dict[uuid.UUID, list[AssessmentSession]] = {}
    for sess in sessions:
        sessions_by_user.setdefault(sess.user_id, []).append(sess)

    lesson_model = getattr(models, "Lesson", None)
    progress_model = getattr(models, "UserLessonProgress", None) or getattr(
        models, "LessonProgress", None
    )

    total_lessons = 0
    completed_lessons_map: dict[uuid.UUID, int] = {}

    if lesson_model is not None:
        is_pub = getattr(lesson_model, "is_published", None)
        if is_pub is not None:
            total_lessons = db.query(lesson_model).filter(is_pub.is_(True)).count()
        else:
            total_lessons = db.query(lesson_model).count()

    if progress_model is not None and student_ids:
        is_comp = getattr(progress_model, "is_completed", None)
        prog_query = db.query(
            progress_model.user_id, func.count(progress_model.id)
        ).filter(progress_model.user_id.in_(student_ids))
        if is_comp is not None:
            prog_query = prog_query.filter(is_comp.is_(True))
        completed_lessons_map = {
            uid: int(cnt)
            for uid, cnt in prog_query.group_by(progress_model.user_id).all()
        }

    result: list[AdminStudentItem] = []
    for student in students:
        user_sessions = sessions_by_user.get(student.id, [])
        completed = [s for s in user_sessions if s.status == "completed"]
        latest_completed = completed[0] if completed else None
        latest_pred = (
            predictions.get(latest_completed.id) if latest_completed else None
        )

        acc_values = [
            s.accuracy_percent
            for s in completed
            if s.accuracy_percent is not None
        ]
        avg_acc = (
            round(sum(acc_values) / len(acc_values), 1) if acc_values else None
        )

        last_active = (
            user_sessions[0].started_at
            if user_sessions
            else getattr(student, "created_at", None)
        )

        result.append(
            AdminStudentItem(
                id=student.id,
                full_name=student.full_name,
                email=student.email,
                is_active=student.is_active,
                created_at=getattr(student, "created_at", None),
                total_sessions=len(user_sessions),
                completed_sessions=len(completed),
                completed_lessons=completed_lessons_map.get(student.id, 0),
                total_lessons=total_lessons,
                avg_accuracy_percent=avg_acc,
                latest_cognitive_index=(
                    latest_pred.cognitive_index if latest_pred else None
                ),
                latest_tier=latest_pred.predicted_tier if latest_pred else None,
                latest_persona=(
                    latest_pred.behavior_cluster if latest_pred else None
                ),
                latest_session_id=(
                    latest_completed.id if latest_completed else None
                ),
                last_active_at=last_active,
            )
        )

    return result


@router.get(
    "/admin/sessions",
    response_model=list[AdminSessionLogItem],
    tags=["Admin"],
)
def list_all_sessions(
    user_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    query = db.query(AssessmentSession)

    if user_id is not None:
        query = query.filter(AssessmentSession.user_id == user_id)
    if status_filter:
        query = query.filter(AssessmentSession.status == status_filter)

    sessions = query.order_by(AssessmentSession.started_at.desc()).limit(200).all()

    session_ids = [s.id for s in sessions]
    user_ids = list({s.user_id for s in sessions})

    users_map = {}
    if user_ids:
        user_rows = db.query(User).filter(User.id.in_(user_ids)).all()
        users_map = {u.id: u for u in user_rows}

    predictions = {}
    if session_ids:
        pred_rows = (
            db.query(MLPrediction)
            .filter(MLPrediction.session_id.in_(session_ids))
            .all()
        )
        predictions = {p.session_id: p for p in pred_rows}

    response_counts: dict[uuid.UUID, int] = {}
    response_model = getattr(models, "QuestionResponse", None) or getattr(
        models, "SessionResponse", None
    )
    if response_model is not None and session_ids:
        response_counts = {
            sid: int(cnt)
            for sid, cnt in db.query(
                response_model.session_id, func.count(response_model.id)
            )
            .filter(response_model.session_id.in_(session_ids))
            .group_by(response_model.session_id)
            .all()
        }

    topics_map = {}
    topic_model = getattr(models, "Topic", None)
    topic_ids = list(
        {
            getattr(s, "target_topic_id", None)
            for s in sessions
            if getattr(s, "target_topic_id", None) is not None
        }
    )
    if topic_model is not None and topic_ids:
        topic_rows = db.query(topic_model).filter(topic_model.id.in_(topic_ids)).all()
        topics_map = {t.id: t.name for t in topic_rows}

    result: list[AdminSessionLogItem] = []
    for sess in sessions:
        student = users_map.get(sess.user_id)
        pred = predictions.get(sess.id)
        target_tid = getattr(sess, "target_topic_id", None)

        result.append(
            AdminSessionLogItem(
                session_id=sess.id,
                user_id=sess.user_id,
                student_name=student.full_name if student else "Unknown",
                student_email=student.email if student else "—",
                mode=getattr(sess, "mode", None) or "full_adaptive",
                target_topic_name=topics_map.get(target_tid) if target_tid else None,
                status=sess.status,
                answered_questions=response_counts.get(sess.id, 0),
                total_questions=sess.total_questions,
                accuracy_percent=sess.accuracy_percent,
                avg_response_time_ms=sess.avg_response_time_ms,
                cognitive_index=pred.cognitive_index if pred else None,
                predicted_tier=pred.predicted_tier if pred else None,
                behavior_cluster=pred.behavior_cluster if pred else None,
                started_at=sess.started_at,
                completed_at=sess.completed_at,
            )
        )

    return result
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