import random
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import (
    AssessmentSession,
    CognitiveDomain,
    DomainScore,
    MLPrediction,
    Question,
    SessionResponse,
    Topic,
    User,
)
from app.schemas.assessment import (
    AdaptiveDecision,
    DomainScoreItem,
    MLPredictionPayload,
    QuestionPayload,
    ResponseHistoryItem,
    SessionReportResponse,
    SessionStartRequest,
    SessionStartResponse,
    SessionSummaryItem,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.services.ml_service import ml_service
from app.services.security import get_current_user

router = APIRouter(prefix="/sessions", tags=["Adaptive Assessment"])

VALID_MODES = {"full_adaptive", "topic_practice"}


def _to_question_payload(question: Question) -> QuestionPayload:
    domain = question.domain
    topic = question.topic

    return QuestionPayload(
        id=question.id,
        domain_id=domain.id,
        domain_code=domain.code,
        domain_name=domain.name,
        topic_id=question.topic_id,
        topic_name=topic.name if topic else None,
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
    topic_id: uuid.UUID | None = None,
) -> Question:
    query = (
        db.query(Question)
        .options(joinedload(Question.domain), joinedload(Question.topic))
        .filter(
            Question.domain_id == domain_id,
            Question.is_active.is_(True),
        )
    )

    if topic_id is not None:
        query = query.filter(Question.topic_id == topic_id)

    if exclude_ids:
        query = query.filter(Question.id.notin_(exclude_ids))

    candidates = query.all()

    # For topic practice, fall back to the same domain only if topic pool is exhausted.
    if not candidates and topic_id is not None:
        domain_fallback = (
            db.query(Question)
            .options(joinedload(Question.domain), joinedload(Question.topic))
            .filter(
                Question.domain_id == domain_id,
                Question.is_active.is_(True),
            )
        )
        if exclude_ids:
            domain_fallback = domain_fallback.filter(Question.id.notin_(exclude_ids))
        candidates = domain_fallback.all()

    # Fall back to another domain only when necessary.
    if not candidates:
        fallback_query = (
            db.query(Question)
            .options(joinedload(Question.domain), joinedload(Question.topic))
            .filter(Question.is_active.is_(True))
        )

        if exclude_ids:
            fallback_query = fallback_query.filter(
                Question.id.notin_(exclude_ids)
            )

        candidates = fallback_query.all()

    if not candidates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active unseen questions available in the question bank",
        )

    exact_match = [
        question
        for question in candidates
        if question.difficulty == target_difficulty
    ]

    if exact_match:
        return random.choice(exact_match)

    candidates.sort(
        key=lambda question: abs(question.difficulty - target_difficulty)
    )

    best_distance = abs(candidates[0].difficulty - target_difficulty)

    nearest = [
        question
        for question in candidates
        if abs(question.difficulty - target_difficulty) == best_distance
    ]

    return random.choice(nearest)


def _compute_streak(responses: list[SessionResponse]) -> int:
    streak = 0

    for response in sorted(responses, key=lambda item: item.question_order):
        if response.is_correct:
            streak = streak + 1 if streak >= 0 else 1
        else:
            streak = streak - 1 if streak <= 0 else -1

    return streak


def _finalize_session(
    db: Session,
    session: AssessmentSession,
) -> None:
    responses = (
        db.query(SessionResponse)
        .options(
            joinedload(SessionResponse.question).joinedload(Question.domain)
        )
        .filter(SessionResponse.session_id == session.id)
        .order_by(SessionResponse.question_order.asc())
        .all()
    )

    total = len(responses)
    correct_total = sum(1 for response in responses if response.is_correct)

    avg_time_ms = (
        int(round(sum(r.response_time_ms for r in responses) / total))
        if total
        else 0
    )

    accuracy_percent = (
        round((correct_total / total) * 100.0, 2) if total else 0.0
    )

    domain_buckets: dict[uuid.UUID, list[SessionResponse]] = {}

    for response in responses:
        domain_id = response.question.domain_id
        domain_buckets.setdefault(domain_id, []).append(response)

    domain_scores_by_code: dict[str, float] = {}

    for domain_id, bucket in domain_buckets.items():
        question_count = len(bucket)
        correct_count = sum(1 for response in bucket if response.is_correct)

        weighted_num = sum(
            (1 if response.is_correct else 0) * response.difficulty_at_attempt
            for response in bucket
        )

        weighted_den = (
            sum(response.difficulty_at_attempt for response in bucket) or 1
        )

        weighted_ratio = weighted_num / weighted_den

        domain_avg_ms = int(
            round(
                sum(response.response_time_ms for response in bucket)
                / question_count
            )
        )

        domain_code = bucket[0].question.domain.code
        domain_scores_by_code[domain_code] = weighted_ratio

        db.add(
            DomainScore(
                session_id=session.id,
                domain_id=domain_id,
                questions_answered=question_count,
                correct_answers=correct_count,
                normalized_score=round(weighted_ratio * 100.0, 2),
                avg_response_time_ms=domain_avg_ms,
            )
        )

    ml_responses = [
        {
            "is_correct": response.is_correct,
            "difficulty": response.difficulty_at_attempt,
            "speed_ratio": min(
                max(
                    (response.response_time_ms / 1000.0)
                    / response.question.time_limit_seconds,
                    0.05,
                ),
                1.0,
            ),
        }
        for response in responses
    ]

    prediction_data = ml_service.predict_session_outcome(
        responses=ml_responses,
        domain_scores_by_code=domain_scores_by_code,
        final_theta=session.current_theta,
    )

    db.add(
        MLPrediction(
            session_id=session.id,
            **prediction_data,
        )
    )

    session.status = "completed"
    session.overall_score = prediction_data["cognitive_index"]
    session.accuracy_percent = accuracy_percent
    session.avg_response_time_ms = avg_time_ms
    session.completed_at = datetime.now(timezone.utc)
    session.current_question_id = None


@router.post(
    "/start",
    response_model=SessionStartResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_session(
    payload: SessionStartRequest | None = Body(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    requested_mode = payload.mode if payload else None
    target_topic_id = payload.target_topic_id if payload else None
    requested_total = payload.total_questions if payload else None

    if requested_mode is None:
        mode = "topic_practice" if target_topic_id is not None else "full_adaptive"
    else:
        mode = requested_mode

    if mode not in VALID_MODES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid assessment mode '{mode}'. Use 'full_adaptive' or 'topic_practice'.",
        )

    target_topic: Topic | None = None

    if mode == "topic_practice":
        if target_topic_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="target_topic_id is required when mode is 'topic_practice'",
            )

        target_topic = (
            db.query(Topic)
            .filter(Topic.id == target_topic_id, Topic.is_active.is_(True))
            .first()
        )
        if target_topic is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target topic not found",
            )

        available_count = (
            db.query(func.count(Question.id))
            .filter(
                Question.topic_id == target_topic.id,
                Question.is_active.is_(True),
            )
            .scalar()
            or 0
        )
        if available_count == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No active questions available for this topic yet",
            )

        desired_total = requested_total if requested_total is not None else 5
        total_questions = min(desired_total, available_count)
    else:
        domains = (
            db.query(CognitiveDomain)
            .filter(CognitiveDomain.is_active.is_(True))
            .all()
        )
        if not domains:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No active cognitive domains configured",
            )
        total_questions = requested_total if requested_total is not None else 12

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
        stale.current_question_id = None

    session = AssessmentSession(
        user_id=current_user.id,
        status="in_progress",
        mode=mode,
        target_topic_id=target_topic.id if target_topic else None,
        total_questions=total_questions,
        current_difficulty=2,
        current_theta=0.0,
    )

    db.add(session)
    db.flush()

    if mode == "topic_practice" and target_topic is not None:
        first_question = _pick_question(
            db=db,
            domain_id=target_topic.domain_id,
            topic_id=target_topic.id,
            target_difficulty=2,
            exclude_ids=set(),
        )
    else:
        first_domain = random.choice(domains)
        first_question = _pick_question(
            db=db,
            domain_id=first_domain.id,
            target_difficulty=2,
            exclude_ids=set(),
        )

    session.current_question_id = first_question.id
    session.current_difficulty = first_question.difficulty

    db.commit()

    return SessionStartResponse(
        session_id=session.id,
        status=session.status,
        mode=session.mode,
        target_topic_id=session.target_topic_id,
        target_topic_name=target_topic.name if target_topic else None,
        total_questions=session.total_questions,
        current_question_number=1,
        current_difficulty=session.current_difficulty,
        current_theta=session.current_theta,
        question=_to_question_payload(first_question),
    )


@router.post(
    "/{session_id}/answer",
    response_model=SubmitAnswerResponse,
)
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
        .with_for_update()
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

    if (
        session.current_question_id is None
        or payload.question_id != session.current_question_id
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This question is not currently assigned to this session",
        )

    question = (
        db.query(Question)
        .options(joinedload(Question.domain), joinedload(Question.topic))
        .filter(Question.id == session.current_question_id)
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

    answered_ids = {response.question_id for response in existing_responses}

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
        max(
            (payload.response_time_ms / 1000.0) / question.time_limit_seconds,
            0.05,
        ),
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

    rolling_accuracy = (
        sum(1 for response in all_responses if response.is_correct)
        / len(all_responses)
    )

    avg_speed_ratio = sum(
        min(
            max(
                (response.response_time_ms / 1000.0)
                / (
                    response.question.time_limit_seconds
                    if response.question
                    else 60
                ),
                0.05,
            ),
            1.0,
        )
        for response in all_responses
    ) / len(all_responses)

    current_streak = _compute_streak(all_responses)

    if session.mode == "topic_practice" and session.target_topic_id is not None:
        next_difficulty, diff_probs = ml_service.predict_next_difficulty(
            current_theta=new_theta,
            rolling_accuracy=rolling_accuracy,
            domain_accuracy=rolling_accuracy,
            avg_speed_ratio=avg_speed_ratio,
            current_streak=current_streak,
        )

        target_topic = (
            db.query(Topic).filter(Topic.id == session.target_topic_id).first()
        )
        next_domain_id = (
            target_topic.domain_id if target_topic else question.domain_id
        )

        next_question = _pick_question(
            db=db,
            domain_id=next_domain_id,
            topic_id=session.target_topic_id,
            target_difficulty=next_difficulty,
            exclude_ids=answered_ids,
        )
    else:
        domains = (
            db.query(CognitiveDomain)
            .filter(CognitiveDomain.is_active.is_(True))
            .all()
        )

        if not domains:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No active cognitive domains configured",
            )

        domain_counts: dict[uuid.UUID, int] = {
            domain.id: 0 for domain in domains
        }
        domain_correct: dict[uuid.UUID, int] = {
            domain.id: 0 for domain in domains
        }

        for response in all_responses:
            domain_id = (
                response.question.domain_id
                if response.question
                else question.domain_id
            )
            if domain_id in domain_counts:
                domain_counts[domain_id] += 1
                if response.is_correct:
                    domain_correct[domain_id] += 1

        min_count = min(domain_counts.values())
        least_tested = [
            domain
            for domain in domains
            if domain_counts[domain.id] == min_count
        ]
        next_domain = random.choice(least_tested)

        if domain_counts[next_domain.id] > 0:
            domain_accuracy = (
                domain_correct[next_domain.id] / domain_counts[next_domain.id]
            )
        else:
            domain_accuracy = rolling_accuracy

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

    session.current_question_id = next_question.id
    session.current_difficulty = next_question.difficulty
    actual_next_domain = next_question.domain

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
            next_domain_code=actual_next_domain.code,
        ),
        next_question=_to_question_payload(next_question),
    )


@router.get(
    "",
    response_model=list[SessionSummaryItem],
)
def list_my_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(AssessmentSession)
        .options(
            joinedload(AssessmentSession.responses),
            joinedload(AssessmentSession.target_topic),
        )
        .filter(AssessmentSession.user_id == current_user.id)
        .order_by(AssessmentSession.started_at.desc())
        .all()
    )

    session_ids = [session.id for session in sessions]
    predictions = {}

    if session_ids:
        pred_rows = (
            db.query(MLPrediction)
            .filter(MLPrediction.session_id.in_(session_ids))
            .all()
        )
        predictions = {
            prediction.session_id: prediction for prediction in pred_rows
        }

    result = []

    for session in sessions:
        prediction = predictions.get(session.id)

        result.append(
            SessionSummaryItem(
                session_id=session.id,
                status=session.status,
                mode=session.mode or "full_adaptive",
                target_topic_id=session.target_topic_id,
                target_topic_name=(
                    session.target_topic.name if session.target_topic else None
                ),
                total_questions=session.total_questions,
                answered_questions=len(session.responses),
                overall_score=session.overall_score,
                accuracy_percent=session.accuracy_percent,
                avg_response_time_ms=session.avg_response_time_ms,
                predicted_tier=(
                    prediction.predicted_tier if prediction else None
                ),
                behavior_cluster=(
                    prediction.behavior_cluster if prediction else None
                ),
                cognitive_index=(
                    prediction.cognitive_index if prediction else None
                ),
                started_at=session.started_at,
                completed_at=session.completed_at,
            )
        )

    return result


@router.get(
    "/{session_id}/report",
    response_model=SessionReportResponse,
)
def get_session_report(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(AssessmentSession)
        .options(
            joinedload(AssessmentSession.target_topic),
            joinedload(AssessmentSession.domain_scores).joinedload(
                DomainScore.domain
            ),
            joinedload(AssessmentSession.responses)
            .joinedload(SessionResponse.question)
            .joinedload(Question.domain),
            joinedload(AssessmentSession.responses)
            .joinedload(SessionResponse.question)
            .joinedload(Question.topic),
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
        db.query(MLPrediction)
        .filter(MLPrediction.session_id == session.id)
        .first()
    )

    if prediction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ML prediction record not found for this session",
        )

    domain_items = [
        DomainScoreItem(
            domain_id=domain_score.domain_id,
            domain_code=domain_score.domain.code,
            domain_name=domain_score.domain.name,
            questions_answered=domain_score.questions_answered,
            correct_answers=domain_score.correct_answers,
            normalized_score=domain_score.normalized_score,
            avg_response_time_ms=domain_score.avg_response_time_ms,
        )
        for domain_score in sorted(
            session.domain_scores,
            key=lambda item: item.domain.code,
        )
    ]

    response_items = [
        ResponseHistoryItem(
            question_order=response.question_order,
            domain_code=response.question.domain.code,
            domain_name=response.question.domain.name,
            topic_id=response.question.topic_id,
            topic_name=(
                response.question.topic.name
                if response.question.topic
                else None
            ),
            prompt=response.question.prompt,
            difficulty_at_attempt=response.difficulty_at_attempt,
            selected_option_index=response.selected_option_index,
            correct_option_index=response.question.correct_option_index,
            is_correct=response.is_correct,
            response_time_ms=response.response_time_ms,
            theta_after=response.theta_after,
            explanation=response.question.explanation,
        )
        for response in sorted(
            session.responses,
            key=lambda item: item.question_order,
        )
    ]

    return SessionReportResponse(
        session_id=session.id,
        status=session.status,
        mode=session.mode or "full_adaptive",
        target_topic_id=session.target_topic_id,
        target_topic_name=(
            session.target_topic.name if session.target_topic else None
        ),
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