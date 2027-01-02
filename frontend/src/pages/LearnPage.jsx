import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Clock,
  Layers,
} from "lucide-react";
import { apiRequest } from "../api/client";

function formatStudyTime(totalSeconds) {
  if (!totalSeconds || totalSeconds <= 0) return "0m";
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  if (hours > 0) return `${hours}h ${minutes}m`;
  if (minutes > 0) return `${minutes}m ${seconds}s`;
  return `${seconds}s`;
}

export default function LearnPage() {
  const [domains, setDomains] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadLearningHub() {
    setLoading(true);
    setError("");
    try {
      const [domainsData, summaryData] = await Promise.all([
        apiRequest("/learning/domains"),
        apiRequest("/learning/progress"),
      ]);
      setDomains(domainsData);
      setSummary(summaryData);
    } catch (err) {
      setError(err.message || "Failed to load learning modules.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadLearningHub();
  }, []);

  if (loading) {
    return <div className="center-box">Loading learning hub...</div>;
  }

  return (
    <main className="container stack">
      <div className="page-header">
        <div>
          <h1 className="page-title">Learning Hub</h1>
          <p className="page-subtitle">
            Build mastery across all four cognitive domains before taking your
            next adaptive assessment.
          </p>
        </div>
        <Link to="/test" className="btn btn-primary">
          Take Adaptive Test
        </Link>
      </div>

      {error && (
        <div className="alert-error row-between">
          <span>{error}</span>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={loadLearningHub}
          >
            Retry
          </button>
        </div>
      )}

      {summary && (
        <section className="grid-3">
          <div className="card">
            <div className="stat-label">Lessons Completed</div>
            <div className="stat-value">
              {summary.completed_lessons} / {summary.total_lessons}
            </div>
            <div className="stat-sub">Published curriculum lessons</div>
          </div>

          <div className="card">
            <div className="stat-label">Overall Mastery Progress</div>
            <div className="stat-value">
              {summary.completion_percentage.toFixed(1)}%
            </div>
            <div className="progress-track" style={{ marginTop: "10px" }}>
              <div
                className="progress-fill emerald"
                style={{
                  width: `${Math.min(100, summary.completion_percentage)}%`,
                }}
              />
            </div>
          </div>

          <div className="card">
            <div className="stat-label">Total Study Time</div>
            <div className="stat-value row">
              <Clock size={22} color="#4f46e5" />
              <span>{formatStudyTime(summary.total_time_spent_seconds)}</span>
            </div>
            <div className="stat-sub">Recorded across completed & active reads</div>
          </div>
        </section>
      )}

      <section className="stack">
        <div>
          <h2 className="card-title">Cognitive Domains</h2>
          <p className="card-subtitle">
            Choose a domain to explore topics, prerequisites, and guided
            lessons.
          </p>
        </div>

        <div className="grid-2">
          {domains.map((domain) => {
            const pct =
              domain.total_lessons > 0
                ? Math.round(
                    (domain.completed_lessons / domain.total_lessons) * 100
                  )
                : 0;
            const isComplete =
              domain.total_lessons > 0 &&
              domain.completed_lessons === domain.total_lessons;

            return (
              <article key={domain.id} className="card lms-card">
                <div className="stack" style={{ gap: "10px" }}>
                  <div className="row-between">
                    <span className="badge badge-indigo">
                      <Layers size={13} />
                      <span>{domain.total_topics} Topics</span>
                    </span>
                    <span
                      className={`badge ${
                        isComplete ? "badge-emerald" : "badge-slate"
                      }`}
                    >
                      {isComplete && <CheckCircle2 size={13} />}
                      <span>
                        {domain.completed_lessons}/{domain.total_lessons}{" "}
                        Lessons
                      </span>
                    </span>
                  </div>

                  <div>
                    <h3 className="card-title" style={{ fontSize: "1.18rem" }}>
                      {domain.name}
                    </h3>
                    <p
                      className="card-subtitle"
                      style={{ marginBottom: 0, lineHeight: 1.5 }}
                    >
                      {domain.description}
                    </p>
                  </div>
                </div>

                <div className="stack" style={{ gap: "12px" }}>
                  <div>
                    <div
                      className="row-between"
                      style={{ fontSize: "0.84rem", marginBottom: "6px" }}
                    >
                      <span style={{ color: "var(--muted)" }}>Progress</span>
                      <strong>{pct}%</strong>
                    </div>
                    <div className="progress-track">
                      <div
                        className={`progress-fill ${
                          isComplete ? "emerald" : ""
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>

                  <div className="row-between">
                    <span
                      className="row"
                      style={{
                        gap: "6px",
                        fontSize: "0.85rem",
                        color: "var(--muted)",
                      }}
                    >
                      <BookOpen size={15} />
                      <span>{domain.total_lessons} guided lessons</span>
                    </span>

                    <Link
                      to={`/learn/domains/${domain.id}`}
                      className="btn btn-primary btn-sm"
                    >
                      <span>Explore Topics</span>
                      <ChevronRight size={15} />
                    </Link>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      </section>
    </main>
  );
}