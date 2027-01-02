import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  Target,
  XCircle,
} from "lucide-react";
import { apiRequest } from "../api/client";

const DIFFICULTY_META = {
  1: { label: "Easy", cls: "badge badge-emerald" },
  2: { label: "Medium", cls: "badge badge-amber" },
  3: { label: "Hard", cls: "badge badge-rose" },
};

const OPTION_KEYS = ["A", "B", "C", "D"];

export default function TestPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();

  const topicId = searchParams.get("topicId");
  const navState = location.state || {};
  const startKey = topicId || "full_adaptive";

  const startedKeyRef = useRef(null);
  const questionStartRef = useRef(Date.now());

  const [sessionId, setSessionId] = useState(null);
  const [sessionMode, setSessionMode] = useState(
    topicId ? "topic_practice" : "full_adaptive"
  );
  const [targetTopicName, setTargetTopicName] = useState(
    navState.topicName || null
  );
  const [totalQuestions, setTotalQuestions] = useState(topicId ? 5 : 12);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [question, setQuestion] = useState(null);
  const [selectedIndex, setSelectedIndex] = useState(null);
  const [timeLeft, setTimeLeft] = useState(null);
  const [timedOut, setTimedOut] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (startedKeyRef.current === startKey) return;
    startedKeyRef.current = startKey;

    async function startSession() {
      setLoading(true);
      setError("");
      setQuestion(null);
      setSelectedIndex(null);
      setFeedback(null);
      setTimedOut(false);

      try {
        const bodyPayload = topicId
          ? { mode: "topic_practice", target_topic_id: topicId }
          : { mode: "full_adaptive" };

        const data = await apiRequest("/sessions/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(bodyPayload),
        });

        setSessionId(data.session_id);
        setSessionMode(data.mode || "full_adaptive");
        setTargetTopicName(
          data.target_topic_name || navState.topicName || null
        );
        setTotalQuestions(data.total_questions);
        setQuestionNumber(data.current_question_number);
        setQuestion(data.question);
        setTimeLeft(data.question.time_limit_seconds);
        questionStartRef.current = Date.now();
      } catch (err) {
        setError(err.message || "Could not start assessment session");
      } finally {
        setLoading(false);
      }
    }

    startSession();
  }, [startKey, topicId]);

  useEffect(() => {
    if (!question || feedback || submitting || timeLeft === null) return;
    if (timeLeft <= 0) {
      handleSubmit(null, question.time_limit_seconds * 1000);
      return;
    }
    const timer = setTimeout(() => {
      setTimeLeft((prev) => (prev !== null ? prev - 1 : null));
    }, 1000);
    return () => clearTimeout(timer);
  }, [timeLeft, question, feedback, submitting]);

  async function handleSubmit(overrideIndex, overrideMs) {
    if (!sessionId || !question || submitting || feedback) return;

    const chosen =
      overrideIndex !== undefined ? overrideIndex : selectedIndex;
    const elapsedMs =
      overrideMs !== undefined
        ? overrideMs
        : Math.max(250, Date.now() - questionStartRef.current);

    setSubmitting(true);
    setError("");
    try {
      const result = await apiRequest(`/sessions/${sessionId}/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question_id: question.id,
          selected_option_index: chosen,
          response_time_ms: elapsedMs,
        }),
      });
      setTimedOut(chosen === null);
      setFeedback(result);
    } catch (err) {
      setError(err.message || "Failed to submit answer");
    } finally {
      setSubmitting(false);
    }
  }

  function handleNext() {
    if (!feedback) return;
    if (feedback.completed) {
      navigate(`/report/${sessionId}`);
      return;
    }
    const nextQ = feedback.next_question;
    setQuestion(nextQ);
    setQuestionNumber((prev) => prev + 1);
    setSelectedIndex(null);
    setTimedOut(false);
    setFeedback(null);
    setTimeLeft(nextQ.time_limit_seconds);
    questionStartRef.current = Date.now();
  }

  const isTopicPractice = sessionMode === "topic_practice";
  const backTarget = navState.domainId
    ? `/learn/domains/${navState.domainId}`
    : isTopicPractice
    ? "/learn"
    : "/dashboard";

  if (loading) {
    return (
      <div className="center-box">
        {isTopicPractice
          ? `Preparing ${targetTopicName || "topic"} practice quiz...`
          : "Preparing your adaptive assessment..."}
      </div>
    );
  }

  if (error && !question) {
    return (
      <div className="container">
        <div className="card stack">
          <div className="alert-error">{error}</div>
          <div>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate(backTarget)}
            >
              <ArrowLeft size={16} />
              <span>{isTopicPractice ? "Back to Learning Hub" : "Back to Dashboard"}</span>
            </button>
          </div>
        </div>
      </div>
    );
  }

  const diffInfo = DIFFICULTY_META[question.difficulty] || DIFFICULTY_META[2];
  const progressPct = Math.round((questionNumber / totalQuestions) * 100);

  return (
    <div className="container" style={{ maxWidth: 820 }}>
      <div className="stack">
        <div className="row-between">
          <div className="row">
            <span
              className={`badge ${
                isTopicPractice ? "badge-emerald" : "badge-indigo"
              }`}
            >
              <Target size={13} />
              <span>
                {isTopicPractice
                  ? `Topic Practice${targetTopicName ? `: ${targetTopicName}` : ""}`
                  : "Full Adaptive Assessment"}
              </span>
            </span>
          </div>

          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => navigate(backTarget)}
          >
            <ArrowLeft size={14} />
            <span>Exit</span>
          </button>
        </div>

        <div className="card stack" style={{ gap: 12 }}>
          <div className="row-between">
            <div className="row">
              <strong>
                Question {questionNumber} of {totalQuestions}
              </strong>
              <span className="badge badge-indigo">{question.domain_name}</span>
              {question.topic_name && (
                <span className="badge badge-slate">{question.topic_name}</span>
              )}
              <span className={diffInfo.cls}>{diffInfo.label}</span>
            </div>

            <div className="row">
              <span
                className={`timer-pill ${
                  timeLeft !== null && timeLeft <= 10 ? "urgent" : ""
                }`}
              >
                <Clock size={15} />
                <span>{timeLeft ?? 0}s</span>
              </span>
            </div>
          </div>

          <div className="progress-track">
            <div
              className={`progress-fill ${isTopicPractice ? "emerald" : ""}`}
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        <div className="card">
          {error && (
            <div className="alert-error" style={{ marginBottom: 14 }}>
              {error}
            </div>
          )}

          <div className="question-prompt">{question.prompt}</div>

          <div className="option-list">
            {question.options.map((opt, idx) => {
              let cls = "option-btn";
              if (feedback) {
                if (idx === feedback.correct_option_index) {
                  cls += " correct";
                } else if (idx === selectedIndex && !feedback.is_correct) {
                  cls += " wrong";
                }
              } else if (idx === selectedIndex) {
                cls += " selected";
              }

              return (
                <button
                  key={idx}
                  type="button"
                  className={cls}
                  disabled={Boolean(feedback) || submitting}
                  onClick={() => setSelectedIndex(idx)}
                >
                  <span className="option-key">{OPTION_KEYS[idx]}</span>
                  <span>{opt}</span>
                </button>
              );
            })}
          </div>

          {!feedback ? (
            <div className="row-between" style={{ marginTop: 22 }}>
              <span style={{ fontSize: "0.86rem", color: "#64748b" }}>
                Select an option and submit before the timer ends.
              </span>
              <button
                type="button"
                className="btn btn-primary"
                disabled={selectedIndex === null || submitting}
                onClick={() => handleSubmit()}
              >
                {submitting ? "Submitting..." : "Submit Answer"}
              </button>
            </div>
          ) : (
            <div
              className={`feedback-box ${
                feedback.is_correct ? "correct" : "wrong"
              }`}
            >
              <div className="row" style={{ marginBottom: 8 }}>
                {feedback.is_correct ? (
                  <CheckCircle2 size={20} color="#059669" />
                ) : (
                  <XCircle size={20} color="#dc2626" />
                )}
                <strong>
                  {feedback.is_correct
                    ? "Correct Answer"
                    : timedOut
                    ? "Time Expired"
                    : "Incorrect Answer"}
                </strong>
              </div>

              {feedback.explanation && (
                <p style={{ margin: "0 0 14px", fontSize: "0.93rem" }}>
                  {feedback.explanation}
                </p>
              )}

              <div className="row-between">
                <span style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
                  Updated IRT θ:{" "}
                  <strong>
                    {feedback.theta_after >= 0
                      ? `+${feedback.theta_after.toFixed(2)}`
                      : feedback.theta_after.toFixed(2)}
                  </strong>
                </span>
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={handleNext}
                >
                  <span>
                    {feedback.completed
                      ? "View Assessment Report"
                      : "Next Question"}
                  </span>
                  <ArrowRight size={16} />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}