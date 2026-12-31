import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Award,
  Brain,
  CheckCircle2,
  Clock,
  Sparkles,
  UserCheck,
  XCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiRequest } from "../api/client";

const TIER_ORDER = ["Needs Support", "Developing", "Proficient", "Mastery"];
const TIER_COLORS = {
  "Needs Support": "#dc2626",
  Developing: "#d97706",
  Proficient: "#4f46e5",
  Mastery: "#059669",
};

const SHORT_DOMAIN_NAMES = {
  logical_reasoning: "Logical",
  quantitative_aptitude: "Quantitative",
  pattern_recognition: "Pattern",
  verbal_comprehension: "Verbal",
};

function tierBadgeClass(tier) {
  if (tier === "Mastery") return "badge badge-emerald";
  if (tier === "Proficient") return "badge badge-indigo";
  if (tier === "Developing") return "badge badge-amber";
  return "badge badge-rose";
}

export default function ReportPage() {
  const { sessionId } = useParams();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadReport() {
      try {
        const data = await apiRequest(`/sessions/${sessionId}/report`);
        setReport(data);
      } catch (err) {
        setError(err.message || "Could not load session report");
      } finally {
        setLoading(false);
      }
    }
    loadReport();
  }, [sessionId]);

  if (loading) {
    return <div className="center-box">Generating explainable AI report...</div>;
  }

  if (error || !report) {
    return (
      <div className="container">
        <div className="card stack">
          <div className="alert-error">{error || "Report not found"}</div>
          <div>
            <Link to="/dashboard" className="btn btn-secondary">
              <ArrowLeft size={16} />
              <span>Back to Dashboard</span>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const ml = report.ml_prediction;

  const radarData = report.domain_scores.map((d) => ({
    domain: SHORT_DOMAIN_NAMES[d.domain_code] || d.domain_name,
    score: d.normalized_score,
  }));

  const trajectoryData = report.responses.map((r) => ({
    q: `Q${r.question_order}`,
    theta: r.theta_after ?? 0,
    difficulty: r.difficulty_at_attempt,
  }));

  const xaiData = (ml.feature_importances || []).map((item) => ({
    name: item.label,
    importance: Number((item.importance * 100).toFixed(1)),
  }));

  const tierProbData = TIER_ORDER.map((tier) => ({
    tier,
    probability: Number(((ml.tier_probabilities?.[tier] ?? 0) * 100).toFixed(1)),
    color: TIER_COLORS[tier],
  }));

  return (
    <div className="container stack">
      <div className="page-header">
        <div>
          <h1 className="page-title">AI/ML Cognitive Assessment Report</h1>
          <p className="page-subtitle">
            Completed{" "}
            {report.completed_at
              ? new Date(report.completed_at).toLocaleString()
              : "—"}{" "}
            · Model {ml.model_version}
          </p>
        </div>
        <div className="row">
          <Link to="/dashboard" className="btn btn-secondary">
            <ArrowLeft size={16} />
            <span>Dashboard</span>
          </Link>
          <Link to="/test" className="btn btn-primary">
            <span>Take New Test</span>
          </Link>
        </div>
      </div>

      <div className="grid-4">
        <div className="card">
          <div className="row-between">
            <span className="stat-label">Cognitive Index</span>
            <Brain size={18} color="#4f46e5" />
          </div>
          <div className="stat-value">{ml.cognitive_index} / 100</div>
          <div className="stat-sub">
            Final IRT θ:{" "}
            {ml.estimated_ability_theta >= 0
              ? `+${ml.estimated_ability_theta}`
              : ml.estimated_ability_theta}
          </div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">ML Proficiency Tier</span>
            <Award size={18} color="#059669" />
          </div>
          <div className="stat-value" style={{ fontSize: "1.35rem" }}>
            <span className={tierBadgeClass(ml.predicted_tier)}>
              {ml.predicted_tier}
            </span>
          </div>
          <div className="stat-sub">
            Confidence: {Math.round(ml.confidence_score * 100)}%
          </div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Behavioral Persona</span>
            <UserCheck size={18} color="#d97706" />
          </div>
          <div className="stat-value" style={{ fontSize: "1.2rem" }}>
            {ml.behavior_cluster}
          </div>
          <div className="stat-sub">K-Means Cluster Assignment</div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Accuracy & Pace</span>
            <Clock size={18} color="#4f46e5" />
          </div>
          <div className="stat-value">{report.accuracy_percent ?? 0}%</div>
          <div className="stat-sub">
            Avg {((report.avg_response_time_ms ?? 0) / 1000).toFixed(1)}s / question
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title">Cognitive Domain Profile</h2>
          <p className="card-subtitle">
            Difficulty-weighted performance across all four assessed domains (0–100).
          </p>
          <div className="chart-box">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="domain" />
                <PolarRadiusAxis domain={[0, 100]} />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="#4f46e5"
                  fill="#4f46e5"
                  fillOpacity={0.35}
                />
                <Tooltip formatter={(val) => [`${val}%`, "Weighted Score"]} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title">IRT Ability Trajectory (θ)</h2>
          <p className="card-subtitle">
            Real-time latent ability progression after each adaptive question.
          </p>
          <div className="chart-box">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trajectoryData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="q" />
                <YAxis domain={[-3, 3]} />
                <ReferenceLine y={0} stroke="#94a3b8" strokeDasharray="4 4" />
                <Tooltip
                  formatter={(val, name) => [
                    name === "theta" ? Number(val).toFixed(2) : `L${val}`,
                    name === "theta" ? "IRT θ" : "Difficulty",
                  ]}
                />
                <Line
                  type="monotone"
                  dataKey="theta"
                  stroke="#4f46e5"
                  strokeWidth={2.5}
                  dot={{ r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title">Explainable AI (Top Feature Drivers)</h2>
          <p className="card-subtitle">
            Random Forest feature importances that drove your proficiency classification.
          </p>
          <div className="chart-box">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={xaiData}
                layout="vertical"
                margin={{ left: 20, right: 20 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" unit="%" />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={150}
                  tick={{ fontSize: 12 }}
                />
                <Tooltip formatter={(val) => [`${val}%`, "Importance"]} />
                <Bar dataKey="importance" fill="#4f46e5" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title">Tier Probability Distribution</h2>
          <p className="card-subtitle">
            Classifier confidence across all four cognitive proficiency tiers.
          </p>
          <div className="chart-box">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={tierProbData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="tier" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} unit="%" />
                <Tooltip formatter={(val) => [`${val}%`, "Probability"]} />
                <Bar dataKey="probability" radius={[6, 6, 0, 0]}>
                  {tierProbData.map((entry) => (
                    <Cell key={entry.tier} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ marginBottom: 10 }}>
          <Sparkles size={19} color="#4f46e5" />
          <h2 className="card-title" style={{ margin: 0 }}>
            Personalized AI Recommendations
          </h2>
        </div>
        <ul className="rec-list">
          {(ml.recommendations || []).map((rec, idx) => (
            <li key={idx} className="rec-item">
              {rec}
            </li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2 className="card-title">Domain Breakdown</h2>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Domain</th>
                <th>Correct / Total</th>
                <th>Weighted Score</th>
                <th>Avg Time</th>
              </tr>
            </thead>
            <tbody>
              {report.domain_scores.map((d) => (
                <tr key={d.domain_id}>
                  <td>
                    <strong>{d.domain_name}</strong>
                  </td>
                  <td>
                    {d.correct_answers} / {d.questions_answered}
                  </td>
                  <td>{d.normalized_score}%</td>
                  <td>{(d.avg_response_time_ms / 1000).toFixed(1)}s</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Question-by-Question Review</h2>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>#</th>
                <th>Domain</th>
                <th>Level</th>
                <th>Result</th>
                <th>Time</th>
                <th>θ After</th>
                <th>Question</th>
              </tr>
            </thead>
            <tbody>
              {report.responses.map((r) => (
                <tr key={r.question_order}>
                  <td>{r.question_order}</td>
                  <td>{SHORT_DOMAIN_NAMES[r.domain_code] || r.domain_name}</td>
                  <td>L{r.difficulty_at_attempt}</td>
                  <td>
                    {r.is_correct ? (
                      <CheckCircle2 size={17} color="#059669" />
                    ) : (
                      <XCircle size={17} color="#dc2626" />
                    )}
                  </td>
                  <td>{(r.response_time_ms / 1000).toFixed(1)}s</td>
                  <td>
                    {r.theta_after != null
                      ? r.theta_after >= 0
                        ? `+${r.theta_after}`
                        : r.theta_after
                      : "—"}
                  </td>
                  <td style={{ maxWidth: 420 }}>{r.prompt}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}