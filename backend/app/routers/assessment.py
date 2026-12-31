import random
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import (
    AssessmentSession,
    CognitiveDomain,
    DomainScore,
    MLPrediction,
    Question,
    SessionResponse,
    User,
)
from app.schemas.assessment import (
    AdaptiveDecision,
    DomainScoreItem,
    MLPredictionPayload,
    QuestionPayload,
    ResponseHistoryItem,
    SessionReportResponse,
    SessionStartResponse,
    SessionSummaryItem,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.services.ml_service import ml_service
from app.services.security import get_current_user

router = APIRouter(prefix="/sessions", tags=["Adaptive Assessment"])


def _to_question_payload(question: Question, domain: CognitiveDomain) -> QuestionPayload:
    return QuestionPayload(
        id=question.id,
        domain_id=domain.id,
        domain_code=domain.code,
        domain_name=domain.name,
        prompt=question.prompt,
        options=question.options,
        difficulty=question.difficulty,
        time_limit_seconds=question.time_limit_seconds,
    )


def _pick_question(
    db: Session,
    domain_id: uuid.UUID,
    target_difficulty: int,
    exclude_ids: set[uuid.UUID],
) -> Question:
    query = db.query(Question).filter(
        Question.domain_id == domain_id,
        Question.is_active.is_(True),
    )
    if exclude_ids:
        query = query.filter(Question.id.notin_(exclude_ids))

    candidates = query.all()
    if not candidates:
        fallback_query = db.query(Question).filter(Question.is_active.is_(True))
        if exclude_ids:
            fallback_query = fallback_query.filter(Question.id.notin_(exclude_ids))
        candidates = fallback_query.all()

    if not candidates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active unseen questions available in the question bank",
        )

    exact_match = [q for q in candidates if q.difficulty == target_difficulty]
    if exact_match:
        return random.choice(exact_match)

    candidates.sort(key=lambda q: abs(q.difficulty - target_difficulty))
    best_dist = abs(candidates[0].difficulty - target_difficulty)
    nearest = [q for q in candidates if abs(q.difficulty - target_difficulty) == best_dist]
    return random.choice(nearest)


def _compute_streak(responses: list[SessionResponse]) -> int:
    streak = 0
    for resp in sorted(responses, key=lambda r: r.question_order):
        if resp.is_correct:
            streak = streak + 1 if streak >= 0 else 1
        else:
            streak = streak - 1 if streak <= 0 else -1
    return streak


def _finalize_session(db: Session, session: AssessmentSession) -> None:
    responses = (
        db.query(SessionResponse)
        .options(joinedload(SessionResponse.question).joinedload(Question.domain))
        .filter(SessionResponse.session_id == session.id)
        .order_by(SessionResponse.question_order.asc())
        .all()
    )

    total = len(responses)
    correct_total = sum(1 for r in responses if r.is_correct)
    avg_time_ms = (
        int(round(sum(r.response_time_ms for r in responses) / total)) if total else 0
    )
    accuracy_percent = round((correct_total / total) * 100.0, 2) if total else 0.0

    domain_buckets: dict[uuid.UUID, list[SessionResponse]] = {}
    for resp in responses:
        domain_id = resp.question.domain_id
        domain_buckets.setdefault(domain_id, []).append(resp)

    domain_scores_by_code: dict[str, float] = {}
    for domain_id, bucket in domain_buckets.items():
        q_count = len(bucket)
        c_count = sum(1 for r in bucket if r.is_correct)
        weighted_num = sum(
            (1 if r.is_correct else 0) * r.difficulty_at_attempt for r in bucket
        )
        weighted_den = sum(r.difficulty_at_attempt for r in bucket) or 1
        weighted_ratio = weighted_num / weighted_den
        dom_avg_ms = int(round(sum(r.response_time_ms for r in bucket) / q_count))

        domain_code = bucket[0].question.domain.code
        domain_scores_by_code[domain_code] = weighted_ratio

        db.add(
            DomainScore(
                session_id=session.id,
                domain_id=domain_id,
                questions_answered=q_count,
                correct_answers=c_count,
                normalized_score=round(weighted_ratio * 100.0, 2),
                avg_response_time_ms=dom_avg_ms,
            )
        )

    ml_responses = [
        {
            "is_correct": r.is_correct,
            "difficulty": r.difficulty_at_attempt,
            "speed_ratio": min(
                max((r.response_time_ms / 1000.0) / r.question.time_limit_seconds, 0.05),
                1.0,
            ),
        }
        for r in responses
    ]

    prediction_data = ml_service.predict_session_outcome(
        responses=ml_responses,
        domain_scores_by_code=domain_scores_by_code,
        final_theta=session.current_theta,
    )

    db.add(MLPrediction(session_id=session.id, **prediction_data))

    session.status = "completed"
    session.overall_score = prediction_data["cognitive_index"]
    session.accuracy_percent = accuracy_percent
    session.avg_response_time_ms = avg_time_ms
    session.completed_at = datetime.now(timezone.utc)


@router.post(
    "/start",
    response_model=SessionStartResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_session(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    domains = (
        db.query(CognitiveDomain).filter(CognitiveDomain.is_active.is_(True)).all()
    )
    if not domains:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active cognitive domains configured",
        )

    stale_sessions = (
        db.query(AssessmentSession)
        .filter(
            AssessmentSession.user_id == current_user.id,
            AssessmentSession.status == "in_progress",
        )
        .all()
    )
    for stale in stale_sessions:
        stale.status = "abandoned"

    session = AssessmentSession(
        user_id=current_user.id,
        status="in_progress",
        total_questions=12,
        current_difficulty=2,
        current_theta=0.0,
    )
    db.add(session)
    db.flush()

    first_domain = random.choice(domains)
    first_question = _pick_question(
        db=db,
        domain_id=first_domain.id,
        target_difficulty=2,
        exclude_ids=set(),
    )
    session.current_difficulty = first_question.difficulty
    db.commit()

    return SessionStartResponse(
        session_id=session.id,
        status=session.status,
        total_questions=session.total_questions,
        current_question_number=1,
        current_difficulty=session.current_difficulty,
        current_theta=session.current_theta,
        question=_to_question_payload(first_question, first_domain),
    )


@router.post("/{session_id}/answer", response_model=SubmitAnswerResponse)
def submit_answer(
    session_id: uuid.UUID,
    payload: SubmitAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(AssessmentSession)
        .filter(
            AssessmentSession.id == session_id,
            AssessmentSession.user_id == current_user.id,
        )
        .first()
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment session not found",
        )
    if session.status != "in_progress":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Session is already {session.status}",
        )

    question = (
        db.query(Question)
        .options(joinedload(Question.domain))
        .filter(Question.id == payload.question_id)
        .first()
    )
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    existing_responses = (
        db.query(SessionResponse)
        .options(joinedload(SessionResponse.question))
        .filter(SessionResponse.session_id == session.id)
        .order_by(SessionResponse.question_order.asc())
        .all()
    )
    answered_ids = {r.question_id for r in existing_responses}
    if question.id in answered_ids:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This question has already been answered in this session",
        )

    is_correct = (
        payload.selected_option_index is not None
        and payload.selected_option_index == question.correct_option_index
    )
    speed_ratio = min(
        max((payload.response_time_ms / 1000.0) / question.time_limit_seconds, 0.05),
        1.0,
    )
    new_theta = ml_service.update_theta(
        theta=session.current_theta,
        difficulty=question.difficulty,
        is_correct=is_correct,
        speed_ratio=speed_ratio,
    )
    question_order = len(existing_responses) + 1

    new_response = SessionResponse(
        session_id=session.id,
        question_id=question.id,
        question_order=question_order,
        selected_option_index=payload.selected_option_index,
        is_correct=is_correct,
        difficulty_at_attempt=question.difficulty,
        response_time_ms=payload.response_time_ms,
        theta_after=new_theta,
    )
    db.add(new_response)
    session.current_theta = new_theta
    db.flush()

    all_responses = existing_responses + [new_response]
    answered_ids.add(question.id)

    if question_order >= session.total_questions:
        _finalize_session(db, session)
        db.commit()
        return SubmitAnswerResponse(
            session_id=session.id,
            question_order=question_order,
            total_questions=session.total_questions,
            is_correct=is_correct,
            correct_option_index=question.correct_option_index,
            explanation=question.explanation,
            theta_after=new_theta,
            completed=True,
            adaptive_decision=None,
            next_question=None,
        )

    domains = (
        db.query(CognitiveDomain).filter(CognitiveDomain.is_active.is_(True)).all()
    )
    domain_counts: dict[uuid.UUID, int] = {d.id: 0 for d in domains}
    domain_correct: dict[uuid.UUID, int] = {d.id: 0 for d in domains}
    for r in all_responses:
        d_id = r.question.domain_id if r.question else question.domain_id
        if d_id in domain_counts:
            domain_counts[d_id] += 1
            if r.is_correct:
                domain_correct[d_id] += 1

    min_count = min(domain_counts.values())
    least_tested = [d for d in domains if domain_counts[d.id] == min_count]
    next_domain = random.choice(least_tested)

    rolling_accuracy = sum(1 for r in all_responses if r.is_correct) / len(all_responses)
    if domain_counts[next_domain.id] > 0:
        domain_accuracy = domain_correct[next_domain.id] / domain_counts[next_domain.id]
    else:
        domain_accuracy = rolling_accuracy

    avg_speed_ratio = sum(
        min(
            max(
                (r.response_time_ms / 1000.0)
                / (r.question.time_limit_seconds if r.question else 60),
                0.05,
            ),
            1.0,
        )
        for r in all_responses
    ) / len(all_responses)
    current_streak = _compute_streak(all_responses)

    next_difficulty, diff_probs = ml_service.predict_next_difficulty(
        current_theta=new_theta,
        rolling_accuracy=rolling_accuracy,
        domain_accuracy=domain_accuracy,
        avg_speed_ratio=avg_speed_ratio,
        current_streak=current_streak,
    )

    next_question = _pick_question(
        db=db,
        domain_id=next_domain.id,
        target_difficulty=next_difficulty,
        exclude_ids=answered_ids,
    )
    session.current_difficulty = next_question.difficulty
    db.commit()

    return SubmitAnswerResponse(
        session_id=session.id,
        question_order=question_order,
        total_questions=session.total_questions,
        is_correct=is_correct,
        correct_option_index=question.correct_option_index,
        explanation=question.explanation,
        theta_after=new_theta,
        completed=False,
        adaptive_decision=AdaptiveDecision(
            next_difficulty=next_question.difficulty,
            predicted_probabilities=diff_probs,
            next_domain_code=next_domain.code,
        ),
        next_question=_to_question_payload(next_question, next_domain),
    )


@router.get("", response_model=list[SessionSummaryItem])
def list_my_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(AssessmentSession)
        .options(joinedload(AssessmentSession.responses))
        .filter(AssessmentSession.user_id == current_user.id)
        .order_by(AssessmentSession.started_at.desc())
        .all()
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

    result = []
    for s in sessions:
        pred = predictions.get(s.id)
        result.append(
            SessionSummaryItem(
                session_id=s.id,
                status=s.status,
                total_questions=s.total_questions,
                answered_questions=len(s.responses),
                overall_score=s.overall_score,
                accuracy_percent=s.accuracy_percent,
                avg_response_time_ms=s.avg_response_time_ms,
                predicted_tier=pred.predicted_tier if pred else None,
                behavior_cluster=pred.behavior_cluster if pred else None,
                cognitive_index=pred.cognitive_index if pred else None,
                started_at=s.started_at,
                completed_at=s.completed_at,
            )
        )
    return result


@router.get("/{session_id}/report", response_model=SessionReportResponse)
def get_session_report(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(AssessmentSession)
        .options(
            joinedload(AssessmentSession.domain_scores).joinedload(DomainScore.domain),
            joinedload(AssessmentSession.responses)
            .joinedload(SessionResponse.question)
            .joinedload(Question.domain),
        )
        .filter(AssessmentSession.id == session_id)
        .first()
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment session not found",
        )
    if session.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this report",
        )
    if session.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Report is available only after completing the session",
        )

    prediction = (
        db.query(MLPrediction).filter(MLPrediction.session_id == session.id).first()
    )
    if prediction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ML prediction record not found for this session",
        )

    domain_items = [
        DomainScoreItem(
            domain_id=ds.domain_id,
            domain_code=ds.domain.code,
            domain_name=ds.domain.name,
            questions_answered=ds.questions_answered,
            correct_answers=ds.correct_answers,
            normalized_score=ds.normalized_score,
            avg_response_time_ms=ds.avg_response_time_ms,
        )
        for ds in sorted(session.domain_scores, key=lambda d: d.domain.code)
    ]

    response_items = [
        ResponseHistoryItem(
            question_order=r.question_order,
            domain_code=r.question.domain.code,
            domain_name=r.question.domain.name,
            prompt=r.question.prompt,
            difficulty_at_attempt=r.difficulty_at_attempt,
            selected_option_index=r.selected_option_index,
            correct_option_index=r.question.correct_option_index,
            is_correct=r.is_correct,
            response_time_ms=r.response_time_ms,
            theta_after=r.theta_after,
            explanation=r.question.explanation,
        )
        for r in sorted(session.responses, key=lambda x: x.question_order)
    ]

    return SessionReportResponse(
        session_id=session.id,
        status=session.status,
        total_questions=session.total_questions,
        overall_score=session.overall_score,
        accuracy_percent=session.accuracy_percent,
        avg_response_time_ms=session.avg_response_time_ms,
        started_at=session.started_at,
        completed_at=session.completed_at,
        domain_scores=domain_items,
        ml_prediction=MLPredictionPayload.model_validate(prediction),
        responses=response_items,
    )