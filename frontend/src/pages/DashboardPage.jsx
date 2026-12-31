import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Activity, ArrowRight, Award, Brain, Cpu, Play } from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";

function tierBadgeClass(tier) {
  if (tier === "Mastery") return "badge badge-emerald";
  if (tier === "Proficient") return "badge badge-indigo";
  if (tier === "Developing") return "badge badge-amber";
  return "badge badge-rose";
}

export default function DashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchData() {
      try {
        const [sessionList, overview] = await Promise.all([
          apiRequest("/sessions"),
          apiRequest("/analytics/overview"),
        ]);
        setSessions(sessionList);
        setAnalytics(overview);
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
            Track your adaptive cognitive assessments, IRT ability growth, and ML insights.
          </p>
        </div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate("/test")}
        >
          <Play size={17} />
          <span>Start Adaptive Test</span>
        </button>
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
      </div>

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
                {sessions.map((s) => (
                  <tr key={s.session_id}>
                    <td>{new Date(s.started_at).toLocaleString()}</td>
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
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}