import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Circle,
  Clock,
  ExternalLink,
  RotateCcw,
} from "lucide-react";
import { apiRequest } from "../api/client";

function formatClock(totalSeconds) {
  const safe = Math.max(0, totalSeconds || 0);
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

export default function LessonReaderPage() {
  const { lessonId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();

  const navState = location.state || {};

  const [lesson, setLesson] = useState(null);
  const [topicLessons, setTopicLessons] = useState([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [statusMessage, setStatusMessage] = useState("");

  const elapsedRef = useRef(0);

  async function loadLesson() {
    setLoading(true);
    setError("");
    setStatusMessage("");
    try {
      const lessonData = await apiRequest(`/learning/lessons/${lessonId}`);
      setLesson(lessonData);

      const initialSeconds = lessonData.time_spent_seconds || 0;
      setElapsedSeconds(initialSeconds);
      elapsedRef.current = initialSeconds;

      const siblings = await apiRequest(
        `/learning/topics/${lessonData.topic_id}/lessons`
      );
      setTopicLessons(siblings);
    } catch (err) {
      setError(err.message || "Failed to load lesson.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadLesson();
  }, [lessonId]);

  useEffect(() => {
    if (loading || !lesson) return undefined;

    const timer = setInterval(() => {
      if (document.visibilityState === "visible") {
        elapsedRef.current += 1;
        setElapsedSeconds(elapsedRef.current);
      }
    }, 1000);

    return () => clearInterval(timer);
  }, [loading, lesson?.id]);

  async function handleToggleComplete() {
    if (!lesson || saving) return;

    const nextCompleted = !lesson.is_completed;
    setSaving(true);
    setError("");
    setStatusMessage("");

    try {
      const updated = await apiRequest(
        `/learning/lessons/${lesson.id}/progress`,
        {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            is_completed: nextCompleted,
            time_spent_seconds: elapsedRef.current,
          }),
        }
      );

      setLesson((prev) =>
        prev
          ? {
              ...prev,
              is_completed: updated.is_completed,
              time_spent_seconds: updated.time_spent_seconds,
            }
          : prev
      );

      setTopicLessons((prev) =>
        prev.map((item) =>
          item.id === lesson.id
            ? {
                ...item,
                is_completed: updated.is_completed,
                time_spent_seconds: updated.time_spent_seconds,
              }
            : item
        )
      );

      setStatusMessage(
        updated.is_completed
          ? "Lesson marked as completed and study time saved."
          : "Lesson marked as incomplete."
      );
    } catch (err) {
      setError(err.message || "Failed to update lesson progress.");
    } finally {
      setSaving(false);
    }
  }

  function goToSiblingLesson(targetLesson) {
    if (!targetLesson) return;
    navigate(`/learn/lessons/${targetLesson.id}`, { state: navState });
  }

  if (loading) {
    return <div className="center-box">Loading lesson...</div>;
  }

  if (!lesson) {
    return (
      <main className="container stack">
        <div className="alert-error">{error || "Lesson not found."}</div>
        <div>
          <Link to="/learn" className="btn btn-secondary">
            <ArrowLeft size={16} />
            <span>Back to Learning Hub</span>
          </Link>
        </div>
      </main>
    );
  }

  const currentIndex = topicLessons.findIndex((item) => item.id === lesson.id);
  const prevLesson = currentIndex > 0 ? topicLessons[currentIndex - 1] : null;
  const nextLesson =
    currentIndex >= 0 && currentIndex < topicLessons.length - 1
      ? topicLessons[currentIndex + 1]
      : null;

  const hasSafeResourceUrl =
    typeof lesson.resource_url === "string" &&
    /^https?:\/\//i.test(lesson.resource_url);

  const backHref = navState.domainId
    ? `/learn/domains/${navState.domainId}`
    : "/learn";

  return (
    <main className="container stack">
      <nav className="breadcrumb" aria-label="Breadcrumb">
        <Link to="/learn">Learning Hub</Link>
        {navState.domainId && (
          <>
            <span>/</span>
            <Link to={`/learn/domains/${navState.domainId}`}>
              {navState.domainName || "Domain"}
            </Link>
          </>
        )}
        {navState.topicName && (
          <>
            <span>/</span>
            <span>{navState.topicName}</span>
          </>
        )}
        <span>/</span>
        <span>{lesson.title}</span>
      </nav>

      <div className="page-header">
        <div>
          <div className="row" style={{ gap: "8px", marginBottom: "8px" }}>
            <span className="badge badge-indigo">
              <Clock size={13} />
              <span>{lesson.estimated_minutes} min read</span>
            </span>

            <span className="badge badge-slate">
              <span>Study Time: {formatClock(elapsedSeconds)}</span>
            </span>

            {lesson.is_completed && (
              <span className="badge badge-emerald">
                <CheckCircle2 size={13} />
                <span>Completed</span>
              </span>
            )}
          </div>

          <h1 className="page-title">{lesson.title}</h1>
        </div>

        <Link to={backHref} className="btn btn-secondary">
          <ArrowLeft size={16} />
          <span>{navState.domainId ? "Back to Topics" : "Back to Hub"}</span>
        </Link>
      </div>

      {error && <div className="alert-error">{error}</div>}
      {statusMessage && <div className="alert-success">{statusMessage}</div>}

      <div className="lesson-layout">
        <article className="card stack">
          <div className="markdown-body">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {lesson.content || "_No lesson content available yet._"}
            </ReactMarkdown>
          </div>

          {hasSafeResourceUrl && (
            <div
              className="row-between"
              style={{
                paddingTop: "14px",
                borderTop: "1px solid var(--border)",
              }}
            >
              <span style={{ fontSize: "0.9rem", color: "var(--muted)" }}>
                External reference material
              </span>
              <a
                href={lesson.resource_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-secondary btn-sm"
              >
                <span>Open Resource</span>
                <ExternalLink size={14} />
              </a>
            </div>
          )}

          <div
            className="row-between"
            style={{
              paddingTop: "18px",
              borderTop: "1px solid var(--border)",
            }}
          >
            <button
              type="button"
              className={`btn ${
                lesson.is_completed ? "btn-secondary" : "btn-success"
              }`}
              onClick={handleToggleComplete}
              disabled={saving}
            >
              {lesson.is_completed ? (
                <>
                  <RotateCcw size={16} />
                  <span>{saving ? "Saving..." : "Mark as Incomplete"}</span>
                </>
              ) : (
                <>
                  <CheckCircle2 size={16} />
                  <span>{saving ? "Saving..." : "Mark as Completed"}</span>
                </>
              )}
            </button>

            <div className="row" style={{ gap: "10px" }}>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                disabled={!prevLesson}
                onClick={() => goToSiblingLesson(prevLesson)}
              >
                <ArrowLeft size={15} />
                <span>Previous</span>
              </button>

              <button
                type="button"
                className="btn btn-primary btn-sm"
                disabled={!nextLesson}
                onClick={() => goToSiblingLesson(nextLesson)}
              >
                <span>Next Lesson</span>
                <ArrowRight size={15} />
              </button>
            </div>
          </div>
        </article>

        <aside className="card">
          <h2 className="card-title">Topic Lessons</h2>
          <p className="card-subtitle">
            {topicLessons.filter((item) => item.is_completed).length} of{" "}
            {topicLessons.length} completed
          </p>

          <div className="lesson-list">
            {topicLessons.map((item, idx) => {
              const isCurrent = item.id === lesson.id;
              return (
                <Link
                  key={item.id}
                  to={`/learn/lessons/${item.id}`}
                  state={navState}
                  className={`lesson-row ${isCurrent ? "active" : ""} ${
                    item.is_completed && !isCurrent ? "completed" : ""
                  }`}
                >
                  <div className="row" style={{ gap: "8px", flexWrap: "nowrap" }}>
                    {item.is_completed ? (
                      <CheckCircle2
                        size={16}
                        color="#059669"
                        style={{ flexShrink: 0 }}
                      />
                    ) : (
                      <Circle
                        size={16}
                        color={isCurrent ? "#4f46e5" : "#64748b"}
                        style={{ flexShrink: 0 }}
                      />
                    )}
                    <span style={{ fontSize: "0.88rem" }}>
                      {idx + 1}. {item.title}
                    </span>
                  </div>
                </Link>
              );
            })}
          </div>
        </aside>
      </div>
    </main>
  );
}