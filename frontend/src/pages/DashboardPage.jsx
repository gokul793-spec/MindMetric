import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Award,
  BookOpen,
  Brain,
  Clock,
  Cpu,
  Play,
} from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";

function tierBadgeClass(tier) {
  if (tier === "Mastery") return "badge badge-emerald";
  if (tier === "Proficient") return "badge badge-indigo";
  if (tier === "Developing") return "badge badge-amber";
  return "badge badge-rose";
}

function formatStudyTime(totalSeconds) {
  if (!totalSeconds || totalSeconds <= 0) return "0m";
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  if (hours > 0) return `${hours}h ${minutes}m`;
  if (minutes > 0) return `${minutes}m ${seconds}s`;
  return `${seconds}s`;
}

export default function DashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [learningProgress, setLearningProgress] = useState(null);
  const [learningDomains, setLearningDomains] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchData() {
      try {
        const [sessionList, overview, progress, domains] = await Promise.all([
          apiRequest("/sessions"),
          apiRequest("/analytics/overview"),
          apiRequest("/learning/progress"),
          apiRequest("/learning/domains"),
        ]);
        setSessions(sessionList);
        setAnalytics(overview);
        setLearningProgress(progress);
        setLearningDomains(domains);
      } catch (err) {
        setError(err.message || "Failed to load dashboard data");
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const completedSessions = sessions.filter((s) => s.status === "completed");
  const latest = completedSessions[0] || null;
  const avgAccuracy =
    completedSessions.length > 0
      ? Math.round(
          completedSessions.reduce(
            (sum, s) => sum + (s.accuracy_percent ?? 0),
            0
          ) / completedSessions.length
        )
      : null;
  const modelMetrics = analytics?.model_metrics || null;

  if (loading) {
    return <div className="center-box">Loading your dashboard...</div>;
  }

  return (
    <div className="container stack">
      <div className="page-header">
        <div>
          <h1 className="page-title">Welcome, {user?.full_name}</h1>
          <p className="page-subtitle">
            Track your adaptive cognitive assessments, guided learning progress, and ML insights.
          </p>
        </div>
        <div className="row">
          <Link to="/learn" className="btn btn-secondary">
            <BookOpen size={17} />
            <span>Learning Hub</span>
          </Link>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate("/test")}
          >
            <Play size={17} />
            <span>Start Adaptive Test</span>
          </button>
        </div>
      </div>

      {error && <div className="alert-error">{error}</div>}

      <div className="grid-4">
        <div className="card">
          <div className="row-between">
            <span className="stat-label">Completed Tests</span>
            <Activity size={18} color="#4f46e5" />
          </div>
          <div className="stat-value">{completedSessions.length}</div>
          <div className="stat-sub">{sessions.length} total attempts</div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Latest Cognitive Index</span>
            <Brain size={18} color="#059669" />
          </div>
          <div className="stat-value">
            {latest?.cognitive_index != null ? `${latest.cognitive_index}` : "—"}
          </div>
          <div className="stat-sub">Scale: 0 to 100</div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Predicted Tier</span>
            <Award size={18} color="#d97706" />
          </div>
          <div className="stat-value" style={{ fontSize: "1.3rem" }}>
            {latest?.predicted_tier || "Not yet rated"}
          </div>
          <div className="stat-sub">
            {latest?.behavior_cluster || "Complete 1 test to unlock"}
          </div>
        </div>

        {user?.role === "admin" ? (
          <div className="card">
            <div className="row-between">
              <span className="stat-label">Active Question Bank</span>
              <Cpu size={18} color="#4f46e5" />
            </div>
            <div className="stat-value">{analytics?.active_questions ?? 0}</div>
            <div className="stat-sub">
              ML Engine {modelMetrics?.model_version || "v1.0.0"}
            </div>
          </div>
        ) : (
          <div className="card">
            <div className="row-between">
              <span className="stat-label">Average Accuracy</span>
              <Activity size={18} color="#059669" />
            </div>
            <div className="stat-value">
              {avgAccuracy !== null ? `${avgAccuracy}%` : "—"}
            </div>
            <div className="stat-sub">
              {completedSessions.length > 0
                ? `Across ${completedSessions.length} completed ${
                    completedSessions.length === 1 ? "test" : "tests"
                  }`
                : "Complete 1 test to unlock"}
            </div>
          </div>
        )}
      </div>

      {learningProgress && (
        <div className="card stack">
          <div className="row-between">
            <div>
              <h2 className="card-title">Learning Hub Progress</h2>
              <p className="card-subtitle" style={{ marginBottom: 0 }}>
                {learningProgress.completed_lessons} of {learningProgress.total_lessons} lessons completed
                {" · "}
                {learningProgress.completion_percentage.toFixed(1)}% mastery
              </p>
            </div>
            <div className="row">
              <span className="badge badge-indigo">
                <Clock size={13} />
                <span>{formatStudyTime(learningProgress.total_time_spent_seconds)} studied</span>
              </span>
              <Link to="/learn" className="btn btn-primary btn-sm">
                <span>Continue Learning</span>
                <ArrowRight size={14} />
              </Link>
            </div>
          </div>

          <div className="progress-track">
            <div
              className="progress-fill emerald"
              style={{
                width: `${Math.min(100, learningProgress.completion_percentage)}%`,
              }}
            />
          </div>

          {learningDomains.length > 0 && (
            <div className="grid-4">
              {learningDomains.map((domain) => {
                const pct =
                  domain.total_lessons > 0
                    ? Math.round(
                        (domain.completed_lessons / domain.total_lessons) * 100
                      )
                    : 0;
                return (
                  <Link
                    key={domain.id}
                    to={`/learn/domains/${domain.id}`}
                    className="lesson-row"
                    style={{
                      flexDirection: "column",
                      alignItems: "stretch",
                      gap: "8px",
                    }}
                  >
                    <div className="row-between" style={{ gap: "6px" }}>
                      <strong style={{ fontSize: "0.86rem" }}>{domain.name}</strong>
                    </div>
                    <div
                      className="row-between"
                      style={{ fontSize: "0.8rem", color: "var(--muted)" }}
                    >
                      <span>
                        {domain.completed_lessons}/{domain.total_lessons} lessons
                      </span>
                      <strong>{pct}%</strong>
                    </div>
                    <div className="progress-track" style={{ height: "6px" }}>
                      <div
                        className={`progress-fill ${pct === 100 ? "emerald" : ""}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>
      )}

      {user?.role === "admin" && modelMetrics && (
        <div className="card">
          <h2 className="card-title">Live AI/ML Engine Benchmark</h2>
          <p className="card-subtitle">
            Loaded scikit-learn pipeline powering adaptive selection, proficiency classification, and behavioral clustering.
          </p>
          <div className="grid-3">
            <div className="ml-strip">
              <div>
                <strong>Adaptive Predictor (LogReg + IRT)</strong>
                <div>
                  ROC-AUC: {modelMetrics.adaptive_predictor?.roc_auc} · Brier:{" "}
                  {modelMetrics.adaptive_predictor?.brier_score}
                </div>
              </div>
            </div>
            <div className="ml-strip">
              <div>
                <strong>Tier Classifier (Random Forest)</strong>
                <div>
                  Accuracy: {Math.round((modelMetrics.tier_classifier?.accuracy || 0) * 100)}% · 5-Fold CV:{" "}
                  {Math.round((modelMetrics.tier_classifier?.cv_5fold_mean || 0) * 100)}%
                </div>
              </div>
            </div>
            <div className="ml-strip">
              <div>
                <strong>Persona Clusterer (K-Means, k=4)</strong>
                <div>
                  Silhouette: {modelMetrics.behavior_clustering?.silhouette_score} · DB Index:{" "}
                  {modelMetrics.behavior_clustering?.davies_bouldin_index}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <h2 className="card-title">Assessment History</h2>
        <p className="card-subtitle">
          Review previous sessions or open full explainable AI reports for completed attempts.
        </p>

        {sessions.length === 0 ? (
          <div style={{ padding: "24px 0", textAlign: "center", color: "#64748b" }}>
            No assessment sessions yet. Click <strong>Start Adaptive Test</strong> above to begin your first 12-question evaluation.
          </div>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Mode</th>
                  <th>Status</th>
                  <th>Progress</th>
                  <th>Accuracy</th>
                  <th>Cognitive Index</th>
                  <th>ML Tier</th>
                  <th>Persona</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((s) => {
                  const isTopic = s.mode === "topic_practice";
                  return (
                    <tr key={s.session_id}>
                      <td>{new Date(s.started_at).toLocaleString()}</td>
                      <td>
                        <span
                          className={`badge ${
                            isTopic ? "badge-emerald" : "badge-indigo"
                          }`}
                        >
                          {isTopic
                            ? s.target_topic_name
                              ? `Practice: ${s.target_topic_name}`
                              : "Topic Practice"
                            : "Full Adaptive"}
                        </span>
                      </td>
                      <td>
                        <span
                          className={`badge ${
                            s.status === "completed"
                              ? "badge-emerald"
                              : "badge-slate"
                          }`}
                        >
                          {s.status}
                        </span>
                      </td>
                      <td>
                        {s.answered_questions} / {s.total_questions}
                      </td>
                      <td>
                        {s.accuracy_percent != null
                          ? `${s.accuracy_percent}%`
                          : "—"}
                      </td>
                      <td>
                        {s.cognitive_index != null ? s.cognitive_index : "—"}
                      </td>
                      <td>
                        {s.predicted_tier ? (
                          <span className={tierBadgeClass(s.predicted_tier)}>
                            {s.predicted_tier}
                          </span>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td>{s.behavior_cluster || "—"}</td>
                      <td>
                        {s.status === "completed" ? (
                          <Link
                            to={`/report/${s.session_id}`}
                            className="btn btn-secondary btn-sm"
                          >
                            <span>Report</span>
                            <ArrowRight size={14} />
                          </Link>
                        ) : (
                          <span style={{ color: "#94a3b8", fontSize: "0.84rem" }}>
                            Incomplete
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}