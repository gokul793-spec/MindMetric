import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Circle,
  Clock,
  GitBranch,
  Play,
} from "lucide-react";
import { apiRequest } from "../api/client";

export default function DomainTopicsPage() {
  const { domainId } = useParams();
  const [domain, setDomain] = useState(null);
  const [topics, setTopics] = useState([]);
  const [lessonsByTopic, setLessonsByTopic] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDomainData() {
    setLoading(true);
    setError("");
    try {
      const [allDomains, domainTopics] = await Promise.all([
        apiRequest("/learning/domains"),
        apiRequest(`/learning/domains/${domainId}/topics`),
      ]);

      const currentDomain = allDomains.find((d) => d.id === domainId) || null;
      setDomain(currentDomain);
      setTopics(domainTopics);

      const lessonEntries = await Promise.all(
        domainTopics.map(async (topic) => {
          const lessons = await apiRequest(`/learning/topics/${topic.id}/lessons`);
          return [topic.id, lessons];
        })
      );

      setLessonsByTopic(Object.fromEntries(lessonEntries));
    } catch (err) {
      setError(err.message || "Failed to load domain topics.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDomainData();
  }, [domainId]);

  if (loading) {
    return <div className="center-box">Loading domain topics...</div>;
  }

  const completedTopicIds = new Set(
    topics
      .filter((t) => t.total_lessons > 0 && t.completed_lessons === t.total_lessons)
      .map((t) => t.id)
  );

  const domainTotal = domain?.total_lessons || 0;
  const domainCompleted = domain?.completed_lessons || 0;
  const domainPct =
    domainTotal > 0 ? Math.round((domainCompleted / domainTotal) * 100) : 0;

  return (
    <main className="container stack">
      <nav className="breadcrumb" aria-label="Breadcrumb">
        <Link to="/learn">Learning Hub</Link>
        <span>/</span>
        <span>{domain?.name || "Domain Topics"}</span>
      </nav>

      <div className="page-header">
        <div>
          <h1 className="page-title">{domain?.name || "Domain Topics"}</h1>
          <p className="page-subtitle">
            {domain?.description ||
              "Work through each topic in order to build foundational mastery."}
          </p>
        </div>

        <Link to="/learn" className="btn btn-secondary">
          <ArrowLeft size={16} />
          <span>Back to Domains</span>
        </Link>
      </div>

      {error && (
        <div className="alert-error row-between">
          <span>{error}</span>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={loadDomainData}
          >
            Retry
          </button>
        </div>
      )}

      {domain && (
        <section className="card">
          <div className="row-between" style={{ marginBottom: "10px" }}>
            <div className="row">
              <BookOpen size={18} color="#4f46e5" />
              <strong>Domain Completion</strong>
            </div>
            <span className="badge badge-indigo">
              {domainCompleted} / {domainTotal} Lessons ({domainPct}%)
            </span>
          </div>
          <div className="progress-track">
            <div
              className={`progress-fill ${domainPct === 100 ? "emerald" : ""}`}
              style={{ width: `${domainPct}%` }}
            />
          </div>
        </section>
      )}

      <section className="stack">
        {topics.map((topic, index) => {
          const lessons = lessonsByTopic[topic.id] || [];
          const isTopicDone =
            topic.total_lessons > 0 &&
            topic.completed_lessons === topic.total_lessons;
          const prereqDone = topic.prerequisite_topic_id
            ? completedTopicIds.has(topic.prerequisite_topic_id)
            : true;

          return (
            <article key={topic.id} className="card">
              <div className="row-between" style={{ alignItems: "flex-start" }}>
                <div>
                  <div className="row" style={{ gap: "8px", marginBottom: "6px" }}>
                    <span className="badge badge-slate">
                      Topic {index + 1}
                    </span>

                    {topic.prerequisite_topic_name && (
                      <span
                        className={`badge ${
                          prereqDone ? "badge-emerald" : "badge-amber"
                        }`}
                      >
                        <GitBranch size={12} />
                        <span>
                          Prerequisite: {topic.prerequisite_topic_name}
                          {prereqDone ? " (Done)" : ""}
                        </span>
                      </span>
                    )}
                  </div>

                  <h2 className="card-title" style={{ fontSize: "1.18rem" }}>
                    {topic.name}
                  </h2>
                  {topic.description && (
                    <p className="card-subtitle" style={{ marginBottom: 0 }}>
                      {topic.description}
                    </p>
                  )}
                </div>

                <div className="row" style={{ gap: "10px" }}>
                  <span
                    className={`badge ${
                      isTopicDone ? "badge-emerald" : "badge-indigo"
                    }`}
                  >
                    {isTopicDone && <CheckCircle2 size={13} />}
                    <span>
                      {topic.completed_lessons}/{topic.total_lessons} Completed
                    </span>
                  </span>

                  <Link
                    to={`/test?topicId=${topic.id}`}
                    state={{
                      domainId,
                      domainName: domain?.name,
                      topicId: topic.id,
                      topicName: topic.name,
                    }}
                    className="btn btn-primary btn-sm"
                  >
                    <Play size={14} />
                    <span>Practice Topic</span>
                  </Link>
                </div>
              </div>

              <div className="lesson-list">
                {lessons.length === 0 ? (
                  <p className="card-subtitle" style={{ margin: "8px 0 0" }}>
                    No published lessons available for this topic yet.
                  </p>
                ) : (
                  lessons.map((lesson, lessonIdx) => (
                    <Link
                      key={lesson.id}
                      to={`/learn/lessons/${lesson.id}`}
                      state={{
                        domainId,
                        domainName: domain?.name,
                        topicId: topic.id,
                        topicName: topic.name,
                      }}
                      className={`lesson-row ${
                        lesson.is_completed ? "completed" : ""
                      }`}
                    >
                      <div className="row" style={{ gap: "10px" }}>
                        {lesson.is_completed ? (
                          <CheckCircle2 size={18} color="#059669" />
                        ) : (
                          <Circle size={18} color="#64748b" />
                        )}
                        <div>
                          <div style={{ fontWeight: 600 }}>
                            {lessonIdx + 1}. {lesson.title}
                          </div>
                          <div
                            className="row"
                            style={{
                              gap: "10px",
                              fontSize: "0.82rem",
                              color: "var(--muted)",
                            }}
                          >
                            <span className="row" style={{ gap: "4px" }}>
                              <Clock size={13} />
                              <span>{lesson.estimated_minutes} min read</span>
                            </span>
                            {lesson.is_completed && (
                              <span style={{ color: "var(--emerald)", fontWeight: 600 }}>
                                Completed
                              </span>
                            )}
                          </div>
                        </div>
                      </div>

                      <span
                        className="row"
                        style={{
                          gap: "4px",
                          fontSize: "0.86rem",
                          fontWeight: 600,
                          color: "var(--primary)",
                        }}
                      >
                        <span>{lesson.is_completed ? "Review" : "Start"}</span>
                        <ChevronRight size={16} />
                      </span>
                    </Link>
                  ))
                )}
              </div>
            </article>
          );
        })}
      </section>
    </main>
  );
}