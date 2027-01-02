import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertCircle,
  ArrowLeft,
  Award,
  BookOpen,
  Brain,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  RotateCcw,
  Sparkles,
  Target,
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
import { useAuth } from "../context/AuthContext";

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

const DIFFICULTY_LABELS = {
  1: "Easy (L1)",
  2: "Medium (L2)",
  3: "Hard (L3)",
};

const PERSONA_GUIDANCE = {
  "Impulsive Guesser":
    "You answered very quickly, which led to avoidable mistakes. Slow down by 5–10 seconds per question and eliminate wrong options before submitting.",
  "Cautious Thinker":
    "You take your time to verify answers. Focus on building pattern recognition so you can maintain accuracy at a slightly faster pace.",
  "Steady Performer":
    "You kept a balanced pace and consistent accuracy. Push into Medium and Hard practice sets to raise your ceiling.",
  "Fast & Accurate":
    "Strong command of the material with confident pacing. Challenge yourself with harder topics and full adaptive tests.",
};

function tierBadgeClass(tier) {
  if (tier === "Mastery") return "badge badge-emerald";
  if (tier === "Proficient") return "badge badge-indigo";
  if (tier === "Developing") return "badge badge-amber";
  return "badge badge-rose";
}

export default function ReportPage() {
  const { sessionId } = useParams();
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [report, setReport] = useState(null);
  const [showTechnical, setShowTechnical] = useState(false);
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
    return <div className="center-box">Generating your performance report...</div>;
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
  const isTopicPractice = report.mode === "topic_practice";
  const totalCorrect = report.responses.filter((r) => r.is_correct).length;
  const avgSec = ((report.avg_response_time_ms ?? 0) / 1000).toFixed(1);

  const sortedDomains = [...report.domain_scores].sort(
    (a, b) => a.normalized_score - b.normalized_score
  );
  const weakestDomain = sortedDomains[0] || null;

  const difficultyStats = [1, 2, 3]
    .map((level) => {
      const items = report.responses.filter(
        (r) => r.difficulty_at_attempt === level
      );
      if (items.length === 0) return null;
      const correct = items.filter((r) => r.is_correct).length;
      const accuracy = Math.round((correct / items.length) * 100);
      return {
        level,
        label: DIFFICULTY_LABELS[level],
        correct,
        total: items.length,
        accuracy,
      };
    })
    .filter(Boolean);

  const weakDifficulty = [...difficultyStats].sort(
    (a, b) => a.accuracy - b.accuracy
  )[0];

  const personaTip =
    PERSONA_GUIDANCE[ml.behavior_cluster] ||
    "Review the missed questions below and revisit the related lessons before retrying.";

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
          <div className="row" style={{ gap: "8px", marginBottom: "8px" }}>
            <span
              className={`badge ${
                isTopicPractice ? "badge-emerald" : "badge-indigo"
              }`}
            >
              <Target size={13} />
              <span>
                {isTopicPractice
                  ? `Topic Practice${
                      report.target_topic_name
                        ? `: ${report.target_topic_name}`
                        : ""
                    }`
                  : "Full Adaptive Assessment"}
              </span>
            </span>
          </div>
          <h1 className="page-title">Performance & Study Report</h1>
          <p className="page-subtitle">
            Completed{" "}
            {report.completed_at
              ? new Date(report.completed_at).toLocaleString()
              : "—"}
          </p>
        </div>
        <div className="row">
          <Link to="/dashboard" className="btn btn-secondary">
            <ArrowLeft size={16} />
            <span>Dashboard</span>
          </Link>
          {isTopicPractice && report.target_topic_id ? (
            <Link
              to={`/test?topicId=${report.target_topic_id}`}
              state={{ topicName: report.target_topic_name }}
              className="btn btn-primary"
            >
              <RotateCcw size={16} />
              <span>Practice Topic Again</span>
            </Link>
          ) : (
            <Link to="/test" className="btn btn-primary">
              <span>Take New Test</span>
            </Link>
          )}
        </div>
      </div>

      <div className="grid-4">
        <div className="card">
          <div className="row-between">
            <span className="stat-label">Overall Score</span>
            <Brain size={18} color="#4f46e5" />
          </div>
          <div className="stat-value">{ml.cognitive_index} / 100</div>
          <div className="stat-sub">
            {totalCorrect} of {report.total_questions} questions correct
          </div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Proficiency Level</span>
            <Award size={18} color="#059669" />
          </div>
          <div className="stat-value" style={{ fontSize: "1.35rem" }}>
            <span className={tierBadgeClass(ml.predicted_tier)}>
              {ml.predicted_tier}
            </span>
          </div>
          <div className="stat-sub">Based on accuracy & difficulty</div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Test-Taking Style</span>
            <UserCheck size={18} color="#d97706" />
          </div>
          <div className="stat-value" style={{ fontSize: "1.2rem" }}>
            {ml.behavior_cluster}
          </div>
          <div className="stat-sub">Pacing & accuracy pattern</div>
        </div>

        <div className="card">
          <div className="row-between">
            <span className="stat-label">Accuracy & Pace</span>
            <Clock size={18} color="#4f46e5" />
          </div>
          <div className="stat-value">{report.accuracy_percent ?? 0}%</div>
          <div className="stat-sub">Avg {avgSec}s / question</div>
        </div>
      </div>

      <div className="card stack">
        <div className="row-between">
          <div className="row">
            <AlertCircle size={19} color="#4f46e5" />
            <h2 className="card-title" style={{ margin: 0 }}>
              Where You Lagged & How to Improve
            </h2>
          </div>
          {weakestDomain && (
            <Link
              to={`/learn/domains/${weakestDomain.domain_id}`}
              className="btn btn-primary btn-sm"
            >
              <BookOpen size={14} />
              <span>Study {weakestDomain.domain_name}</span>
            </Link>
          )}
        </div>

        <div className="grid-2">
          <div
            className="lesson-row"
            style={{
              flexDirection: "column",
              alignItems: "flex-start",
              gap: "6px",
            }}
          >
            <strong>Key Gap Identified</strong>
            <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--muted)" }}>
              {weakDifficulty && weakDifficulty.accuracy < 100
                ? `Your lowest accuracy was on ${weakDifficulty.label} questions (${weakDifficulty.correct}/${weakDifficulty.total} correct, ${weakDifficulty.accuracy}%). `
                : "You answered every attempted difficulty level cleanly. "}
              {weakestDomain && !isTopicPractice
                ? `Focus first on ${weakestDomain.domain_name} (${weakestDomain.normalized_score}%).`
                : report.target_topic_name
                ? `Revisit the ${report.target_topic_name} lessons before your next attempt.`
                : ""}
            </p>
          </div>

          <div
            className="lesson-row"
            style={{
              flexDirection: "column",
              alignItems: "flex-start",
              gap: "6px",
            }}
          >
            <strong>Pacing Advice ({ml.behavior_cluster})</strong>
            <p style={{ margin: 0, fontSize: "0.92rem", color: "var(--muted)" }}>
              {personaTip}
            </p>
          </div>
        </div>

        {(ml.recommendations || []).length > 0 && (
          <div>
            <div className="row" style={{ marginBottom: 8 }}>
              <Sparkles size={16} color="#4f46e5" />
              <strong style={{ fontSize: "0.95rem" }}>
                Recommended Next Steps
              </strong>
            </div>
            <ul className="rec-list">
              {ml.recommendations.map((rec, idx) => (
                <li key={idx} className="rec-item">
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="grid-2">
        {report.domain_scores.length >= 3 ? (
          <div className="card">
            <h2 className="card-title">Cognitive Domain Profile</h2>
            <p className="card-subtitle">
              Difficulty-weighted performance across assessed domains (0–100).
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
        ) : (
          <div className="card">
            <h2 className="card-title">Accuracy by Difficulty Level</h2>
            <p className="card-subtitle">
              See which question difficulty level needs the most practice.
            </p>
            <div className="chart-box">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={difficultyStats}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" />
                  <YAxis domain={[0, 100]} unit="%" />
                  <Tooltip
                    formatter={(val, _, props) => [
                      `${val}% (${props.payload.correct}/${props.payload.total})`,
                      "Accuracy",
                    ]}
                  />
                  <Bar dataKey="accuracy" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        <div className="card">
          <h2 className="card-title">Domain Breakdown</h2>
          <p className="card-subtitle">
            Jump straight into lessons for any domain where you want to improve.
          </p>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Domain</th>
                  <th>Correct</th>
                  <th>Score</th>
                  <th>Review</th>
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
                    <td>
                      <Link
                        to={`/learn/domains/${d.domain_id}`}
                        className="btn btn-secondary btn-sm"
                      >
                        <BookOpen size={14} />
                        <span>Study</span>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Question-by-Question Review</h2>
        <p className="card-subtitle">
          Review every question and explanation—especially the ones you missed.
        </p>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>#</th>
                <th>Topic</th>
                <th>Level</th>
                <th>Result</th>
                <th>Time</th>
                <th>Question & Explanation</th>
              </tr>
            </thead>
            <tbody>
              {report.responses.map((r) => (
                <tr key={r.question_order}>
                  <td>{r.question_order}</td>
                  <td>
                    <div>{SHORT_DOMAIN_NAMES[r.domain_code] || r.domain_name}</div>
                    {r.topic_name && (
                      <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
                        {r.topic_name}
                      </div>
                    )}
                  </td>
                  <td>L{r.difficulty_at_attempt}</td>
                  <td>
                    {r.is_correct ? (
                      <CheckCircle2 size={17} color="#059669" />
                    ) : (
                      <XCircle size={17} color="#dc2626" />
                    )}
                  </td>
                  <td>{(r.response_time_ms / 1000).toFixed(1)}s</td>
                  <td style={{ maxWidth: 460 }}>
                    <div>{r.prompt}</div>
                    {r.explanation && (
                      <div
                        style={{
                          marginTop: 6,
                          fontSize: "0.84rem",
                          color: r.is_correct ? "var(--muted)" : "#b91c1c",
                        }}
                      >
                        <strong>Explanation:</strong> {r.explanation}
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {isAdmin && (
        <div className="card stack">
          <div className="row-between">
            <div>
              <h2 className="card-title" style={{ marginBottom: 4 }}>
                AI/ML Technical Details
              </h2>
              <p className="card-subtitle" style={{ marginBottom: 0 }}>
                IRT ability curve (θ), Random Forest feature drivers, and tier confidence ({ml.model_version}).
              </p>
            </div>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => setShowTechnical((prev) => !prev)}
            >
              <span>{showTechnical ? "Hide Details" : "Show Details"}</span>
              {showTechnical ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
            </button>
          </div>

          {showTechnical && (
            <div className="stack">
              <div className="card" style={{ boxShadow: "none" }}>
                <h3 className="card-title">IRT Ability Trajectory (θ)</h3>
                <p className="card-subtitle">
                  Final θ:{" "}
                  {ml.estimated_ability_theta >= 0
                    ? `+${ml.estimated_ability_theta}`
                    : ml.estimated_ability_theta}{" "}
                  · Model confidence: {Math.round(ml.confidence_score * 100)}%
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

              <div className="grid-2">
                <div className="card" style={{ boxShadow: "none" }}>
                  <h3 className="card-title">Explainable AI (Top Feature Drivers)</h3>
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

                <div className="card" style={{ boxShadow: "none" }}>
                  <h3 className="card-title">Tier Probability Distribution</h3>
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
            </div>
          )}
        </div>
      )}
    </div>
  );
}