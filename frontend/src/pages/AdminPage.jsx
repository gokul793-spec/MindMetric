import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BarChart3,
  BookOpen,
  Brain,
  Cpu,
  Database,
  Edit2,
  Filter,
  Plus,
  Search,
  Shield,
  Trash2,
  Users,
  X,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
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

const OPTION_KEYS = ["A", "B", "C", "D"];

const DIFFICULTY_LABELS = {
  1: "Easy (L1)",
  2: "Medium (L2)",
  3: "Hard (L3)",
};

function tierBadgeClass(tier) {
  if (tier === "Mastery") return "badge badge-emerald";
  if (tier === "Proficient") return "badge badge-indigo";
  if (tier === "Developing") return "badge badge-amber";
  return "badge badge-rose";
}

const EMPTY_FORM = {
  domain_id: "",
  difficulty: 2,
  time_limit_seconds: 60,
  prompt: "",
  options: ["", "", "", ""],
  correct_option_index: 0,
  explanation: "",
};

export default function AdminPage() {
  const [activeTab, setActiveTab] = useState("overview"); // "overview" | "students" | "questions"

  const [analytics, setAnalytics] = useState(null);
  const [students, setStudents] = useState([]);
  const [sessionLogs, setSessionLogs] = useState([]);
  const [domains, setDomains] = useState([]);
  const [questions, setQuestions] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  // Students & Logs filters
  const [studentSearch, setStudentSearch] = useState("");
  const [selectedStudentId, setSelectedStudentId] = useState(null);
  const [logStatusFilter, setLogStatusFilter] = useState("all");

  // Question Bank filters & form
  const [domainFilter, setDomainFilter] = useState("all");
  const [levelFilter, setLevelFilter] = useState("all");
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [savingQuestion, setSavingQuestion] = useState(false);

  async function loadAllData() {
    setLoading(true);
    setError("");
    try {
      const [overviewData, studentList, logList, domainList, questionList] =
        await Promise.all([
          apiRequest("/analytics/overview"),
          apiRequest("/admin/students"),
          apiRequest("/admin/sessions"),
          apiRequest("/admin/domains"),
          apiRequest("/admin/questions"),
        ]);

      setAnalytics(overviewData);
      setStudents(studentList);
      setSessionLogs(logList);
      setDomains(domainList);
      setQuestions(questionList);

      if (domainList.length > 0) {
        setForm((prev) =>
          prev.domain_id ? prev : { ...prev, domain_id: domainList[0].id }
        );
      }
    } catch (err) {
      setError(err.message || "Failed to load admin portal data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAllData();
  }, []);

  const tierChartData = useMemo(() => {
    const dist = analytics?.tier_distribution || {};
    return TIER_ORDER.map((tier) => ({
      tier,
      count: dist[tier] || 0,
      color: TIER_COLORS[tier],
    }));
  }, [analytics]);

  const personaChartData = useMemo(() => {
    const dist = analytics?.cluster_distribution || {};
    return Object.entries(dist).map(([persona, count]) => ({
      persona,
      count,
    }));
  }, [analytics]);

  const filteredStudents = useMemo(() => {
    const q = studentSearch.trim().toLowerCase();
    if (!q) return students;
    return students.filter(
      (s) =>
        s.full_name.toLowerCase().includes(q) ||
        s.email.toLowerCase().includes(q)
    );
  }, [students, studentSearch]);

  const selectedStudent = useMemo(
    () => students.find((s) => s.id === selectedStudentId) || null,
    [students, selectedStudentId]
  );

  const filteredLogs = useMemo(() => {
    return sessionLogs.filter((log) => {
      if (selectedStudentId && log.user_id !== selectedStudentId) return false;
      if (logStatusFilter !== "all" && log.status !== logStatusFilter)
        return false;
      return true;
    });
  }, [sessionLogs, selectedStudentId, logStatusFilter]);

  const filteredQuestions = useMemo(() => {
    return questions.filter((q) => {
      if (domainFilter !== "all" && q.domain_code !== domainFilter) return false;
      if (levelFilter !== "all" && String(q.difficulty) !== levelFilter)
        return false;
      return true;
    });
  }, [questions, domainFilter, levelFilter]);

  function handleOptionChange(index, value) {
    setForm((prev) => {
      const next = [...prev.options];
      next[index] = value;
      return { ...prev, options: next };
    });
  }

  function startEditQuestion(q) {
    setEditingId(q.id);
    setForm({
      domain_id: q.domain_id,
      difficulty: q.difficulty,
      time_limit_seconds: q.time_limit_seconds,
      prompt: q.prompt,
      options: [...q.options],
      correct_option_index: q.correct_option_index,
      explanation: q.explanation || "",
    });
    setSuccessMsg("");
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function cancelEdit() {
    setEditingId(null);
    setForm({
      ...EMPTY_FORM,
      domain_id: domains[0]?.id || "",
    });
  }

  async function handleQuestionSubmit(e) {
    e.preventDefault();
    setSavingQuestion(true);
    setError("");
    setSuccessMsg("");

    try {
      const payload = {
        domain_id: form.domain_id,
        difficulty: Number(form.difficulty),
        time_limit_seconds: Number(form.time_limit_seconds),
        prompt: form.prompt.trim(),
        options: form.options.map((o) => o.trim()),
        correct_option_index: Number(form.correct_option_index),
        explanation: form.explanation.trim() || null,
      };

      if (editingId) {
        await apiRequest(`/admin/questions/${editingId}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        setSuccessMsg("Question updated successfully.");
      } else {
        await apiRequest("/admin/questions", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        setSuccessMsg("Question added to the active bank.");
      }

      cancelEdit();
      await loadAllData();
    } catch (err) {
      setError(err.message || "Failed to save question");
    } finally {
      setSavingQuestion(false);
    }
  }

  async function handleDeactivateQuestion(id) {
    if (!window.confirm("Deactivate this question from future assessments?")) {
      return;
    }
    setError("");
    setSuccessMsg("");
    try {
      await apiRequest(`/admin/questions/${id}`, { method: "DELETE" });
      setSuccessMsg("Question deactivated.");
      await loadAllData();
    } catch (err) {
      setError(err.message || "Failed to deactivate question");
    }
  }

  if (loading) {
    return <div className="center-box">Loading Admin Portal...</div>;
  }

  const modelMetrics = analytics?.model_metrics || null;

  return (
    <div className="container stack">
      <div className="page-header">
        <div>
          <div className="row" style={{ gap: 8, marginBottom: 6 }}>
            <span className="badge badge-indigo">
              <Shield size={13} />
              <span>Administrator Console</span>
            </span>
          </div>
          <h1 className="page-title">MindMetric Admin Portal</h1>
          <p className="page-subtitle">
            Monitor student registrations, audit assessment logs & AI reports, and manage the question bank.
          </p>
        </div>

        <div className="auth-tabs" style={{ margin: 0, width: "auto" }}>
          <button
            type="button"
            className={`auth-tab ${activeTab === "overview" ? "active" : ""}`}
            onClick={() => setActiveTab("overview")}
            style={{ padding: "8px 16px" }}
          >
            <BarChart3 size={15} />
            <span>Overview & AI</span>
          </button>
          <button
            type="button"
            className={`auth-tab ${activeTab === "students" ? "active" : ""}`}
            onClick={() => setActiveTab("students")}
            style={{ padding: "8px 16px" }}
          >
            <Users size={15} />
            <span>Students & Logs ({students.length})</span>
          </button>
          <button
            type="button"
            className={`auth-tab ${activeTab === "questions" ? "active" : ""}`}
            onClick={() => setActiveTab("questions")}
            style={{ padding: "8px 16px" }}
          >
            <Database size={15} />
            <span>Question Bank ({questions.length})</span>
          </button>
        </div>
      </div>

      {error && <div className="alert-error">{error}</div>}
      {successMsg && (
        <div
          className="card"
          style={{
            background: "#ecfdf5",
            borderColor: "#a7f3d0",
            color: "#065f46",
            padding: "12px 16px",
          }}
        >
          {successMsg}
        </div>
      )}

      {/* TAB 1: OVERVIEW & AI INSIGHTS */}
      {activeTab === "overview" && (
        <div className="stack">
          <div className="grid-4">
            <div className="card">
              <div className="row-between">
                <span className="stat-label">Registered Students</span>
                <Users size={18} color="#4f46e5" />
              </div>
              <div className="stat-value">{analytics?.total_students ?? 0}</div>
              <div className="stat-sub">
                {analytics?.total_users ?? 0} total platform accounts
              </div>
            </div>

            <div className="card">
              <div className="row-between">
                <span className="stat-label">Completed Assessments</span>
                <Activity size={18} color="#059669" />
              </div>
              <div className="stat-value">
                {analytics?.completed_sessions ?? 0}
              </div>
              <div className="stat-sub">
                {analytics?.total_sessions ?? 0} total attempts logged
              </div>
            </div>

            <div className="card">
              <div className="row-between">
                <span className="stat-label">Avg Cognitive Index</span>
                <Brain size={18} color="#d97706" />
              </div>
              <div className="stat-value">
                {analytics?.avg_cognitive_index != null
                  ? `${analytics.avg_cognitive_index}`
                  : "—"}
              </div>
              <div className="stat-sub">
                Avg Accuracy:{" "}
                {analytics?.avg_accuracy_percent != null
                  ? `${analytics.avg_accuracy_percent}%`
                  : "—"}
              </div>
            </div>

            <div className="card">
              <div className="row-between">
                <span className="stat-label">Active Question Bank</span>
                <Cpu size={18} color="#4f46e5" />
              </div>
              <div className="stat-value">
                {analytics?.active_questions ?? 0}
              </div>
              <div className="stat-sub">
                ML Engine {modelMetrics?.model_version || "v1.0.0"}
              </div>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h2 className="card-title">Cohort Proficiency Tiers</h2>
              <p className="card-subtitle">
                Distribution of completed assessments across ML proficiency tiers.
              </p>
              <div className="chart-box">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={tierChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="tier" tick={{ fontSize: 12 }} />
                    <YAxis allowDecimals={false} />
                    <Tooltip formatter={(val) => [`${val}`, "Sessions"]} />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                      {tierChartData.map((entry) => (
                        <Cell key={entry.tier} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h2 className="card-title">Behavioral Persona Breakdown</h2>
              <p className="card-subtitle">
                K-Means test-taking personas detected across student sessions.
              </p>
              {personaChartData.length === 0 ? (
                <div
                  className="center-box"
                  style={{ minHeight: 220, color: "var(--muted)" }}
                >
                  No completed assessments yet.
                </div>
              ) : (
                <div className="chart-box">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={personaChartData}
                      layout="vertical"
                      margin={{ left: 20, right: 20 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis type="number" allowDecimals={false} />
                      <YAxis
                        type="category"
                        dataKey="persona"
                        width={140}
                        tick={{ fontSize: 12 }}
                      />
                      <Tooltip formatter={(val) => [`${val}`, "Sessions"]} />
                      <Bar
                        dataKey="count"
                        fill="#4f46e5"
                        radius={[0, 6, 6, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          {modelMetrics && (
            <div className="card">
              <h2 className="card-title">Live AI/ML Engine Benchmark</h2>
              <p className="card-subtitle">
                Active scikit-learn pipeline powering adaptive selection, proficiency classification, and behavioral clustering.
              </p>
              <div className="grid-3">
                <div className="ml-strip">
                  <div>
                    <strong>Adaptive Predictor (LogReg + IRT)</strong>
                    <div>
                      ROC-AUC: {modelMetrics.adaptive_predictor?.roc_auc} ·
                      Brier: {modelMetrics.adaptive_predictor?.brier_score}
                    </div>
                  </div>
                </div>
                <div className="ml-strip">
                  <div>
                    <strong>Tier Classifier (Random Forest)</strong>
                    <div>
                      Accuracy:{" "}
                      {Math.round(
                        (modelMetrics.tier_classifier?.accuracy || 0) * 100
                      )}
                      % · 5-Fold CV:{" "}
                      {Math.round(
                        (modelMetrics.tier_classifier?.cv_5fold_mean || 0) * 100
                      )}
                      %
                    </div>
                  </div>
                </div>
                <div className="ml-strip">
                  <div>
                    <strong>Persona Clusterer (K-Means, k=4)</strong>
                    <div>
                      Silhouette:{" "}
                      {modelMetrics.behavior_clustering?.silhouette_score} · DB
                      Index:{" "}
                      {modelMetrics.behavior_clustering?.davies_bouldin_index}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: STUDENTS & TEST LOGS */}
      {activeTab === "students" && (
        <div className="stack">
          <div className="card stack">
            <div className="row-between">
              <div>
                <h2 className="card-title" style={{ marginBottom: 4 }}>
                  Registered Students ({filteredStudents.length})
                </h2>
                <p className="card-subtitle" style={{ marginBottom: 0 }}>
                  Inspect every student's learning progress, test count, and latest AI rating.
                </p>
              </div>
              <div className="row" style={{ minWidth: 260 }}>
                <Search size={16} color="#64748b" />
                <input
                  className="input"
                  type="text"
                  placeholder="Search by name or email..."
                  value={studentSearch}
                  onChange={(e) => setStudentSearch(e.target.value)}
                />
              </div>
            </div>

            {filteredStudents.length === 0 ? (
              <div style={{ padding: "20px 0", color: "var(--muted)" }}>
                No students match your search.
              </div>
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Student</th>
                      <th>Lessons</th>
                      <th>Tests</th>
                      <th>Avg Accuracy</th>
                      <th>Latest Score</th>
                      <th>Latest Tier & Persona</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredStudents.map((s) => (
                      <tr key={s.id}>
                        <td>
                          <strong>{s.full_name}</strong>
                          <div
                            style={{
                              fontSize: "0.8rem",
                              color: "var(--muted)",
                            }}
                          >
                            {s.email}
                          </div>
                        </td>
                        <td>
                          <span className="row" style={{ gap: 4 }}>
                            <BookOpen size={14} color="#4f46e5" />
                            <span>
                              {s.completed_lessons} / {s.total_lessons}
                            </span>
                          </span>
                        </td>
                        <td>
                          {s.completed_sessions} / {s.total_sessions}
                        </td>
                        <td>
                          {s.avg_accuracy_percent != null
                            ? `${s.avg_accuracy_percent}%`
                            : "—"}
                        </td>
                        <td>
                          {s.latest_cognitive_index != null
                            ? s.latest_cognitive_index
                            : "—"}
                        </td>
                        <td>
                          {s.latest_tier ? (
                            <div className="stack" style={{ gap: 4 }}>
                              <span className={tierBadgeClass(s.latest_tier)}>
                                {s.latest_tier}
                              </span>
                              {s.latest_persona && (
                                <span
                                  style={{
                                    fontSize: "0.78rem",
                                    color: "var(--muted)",
                                  }}
                                >
                                  {s.latest_persona}
                                </span>
                              )}
                            </div>
                          ) : (
                            "—"
                          )}
                        </td>
                        <td>
                          <div className="row" style={{ gap: 6 }}>
                            <button
                              type="button"
                              className={`btn btn-sm ${
                                selectedStudentId === s.id
                                  ? "btn-primary"
                                  : "btn-secondary"
                              }`}
                              onClick={() =>
                                setSelectedStudentId((prev) =>
                                  prev === s.id ? null : s.id
                                )
                              }
                            >
                              <Filter size={13} />
                              <span>Logs</span>
                            </button>
                            {s.latest_session_id && (
                              <Link
                                to={`/report/${s.latest_session_id}`}
                                className="btn btn-secondary btn-sm"
                              >
                                <span>Report</span>
                                <ArrowRight size={13} />
                              </Link>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="card stack">
            <div className="row-between">
              <div>
                <h2 className="card-title" style={{ marginBottom: 4 }}>
                  Platform Assessment Logs ({filteredLogs.length})
                </h2>
                <p className="card-subtitle" style={{ marginBottom: 0 }}>
                  Every adaptive test and topic practice attempt across all students.
                </p>
              </div>
              <div className="row" style={{ gap: 10 }}>
                {selectedStudent && (
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => setSelectedStudentId(null)}
                  >
                    <span>Student: {selectedStudent.full_name}</span>
                    <X size={14} />
                  </button>
                )}
                <select
                  className="input"
                  style={{ width: "auto" }}
                  value={logStatusFilter}
                  onChange={(e) => setLogStatusFilter(e.target.value)}
                >
                  <option value="all">All Statuses</option>
                  <option value="completed">Completed</option>
                  <option value="in_progress">In Progress</option>
                </select>
              </div>
            </div>

            {filteredLogs.length === 0 ? (
              <div style={{ padding: "20px 0", color: "var(--muted)" }}>
                No assessment logs found for the current filter.
              </div>
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Student</th>
                      <th>Mode</th>
                      <th>Status</th>
                      <th>Progress</th>
                      <th>Accuracy</th>
                      <th>Score</th>
                      <th>ML Tier</th>
                      <th>Report</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredLogs.map((log) => {
                      const isTopic = log.mode === "topic_practice";
                      return (
                        <tr key={log.session_id}>
                          <td>{new Date(log.started_at).toLocaleString()}</td>
                          <td>
                            <strong>{log.student_name}</strong>
                            <div
                              style={{
                                fontSize: "0.78rem",
                                color: "var(--muted)",
                              }}
                            >
                              {log.student_email}
                            </div>
                          </td>
                          <td>
                            <span
                              className={`badge ${
                                isTopic ? "badge-emerald" : "badge-indigo"
                              }`}
                            >
                              {isTopic
                                ? log.target_topic_name
                                  ? `Practice: ${log.target_topic_name}`
                                  : "Topic Practice"
                                : "Full Adaptive"}
                            </span>
                          </td>
                          <td>
                            <span
                              className={`badge ${
                                log.status === "completed"
                                  ? "badge-emerald"
                                  : "badge-slate"
                              }`}
                            >
                              {log.status}
                            </span>
                          </td>
                          <td>
                            {log.answered_questions} / {log.total_questions}
                          </td>
                          <td>
                            {log.accuracy_percent != null
                              ? `${log.accuracy_percent}%`
                              : "—"}
                          </td>
                          <td>
                            {log.cognitive_index != null
                              ? log.cognitive_index
                              : "—"}
                          </td>
                          <td>
                            {log.predicted_tier ? (
                              <span className={tierBadgeClass(log.predicted_tier)}>
                                {log.predicted_tier}
                              </span>
                            ) : (
                              "—"
                            )}
                          </td>
                          <td>
                            {log.status === "completed" ? (
                              <Link
                                to={`/report/${log.session_id}`}
                                className="btn btn-secondary btn-sm"
                              >
                                <span>Full Report</span>
                                <ArrowRight size={13} />
                              </Link>
                            ) : (
                              <span
                                style={{
                                  color: "#94a3b8",
                                  fontSize: "0.84rem",
                                }}
                              >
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
      )}

      {/* TAB 3: QUESTION BANK */}
      {activeTab === "questions" && (
        <div className="stack">
          <div className="grid-4">
            {domains.map((d) => (
              <div key={d.id} className="card">
                <span className="stat-label">
                  {d.code.replace(/_/g, " ").toUpperCase()}
                </span>
                <div className="stat-value">{d.question_count}</div>
                <div className="stat-sub">{d.name}</div>
              </div>
            ))}
          </div>

          <div className="card">
            <div className="row-between" style={{ marginBottom: 14 }}>
              <h2 className="card-title" style={{ margin: 0 }}>
                {editingId ? "Edit Question" : "Add New Question"}
              </h2>
              {editingId && (
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={cancelEdit}
                >
                  Cancel Edit
                </button>
              )}
            </div>

            <form className="stack" onSubmit={handleQuestionSubmit}>
              <div className="grid-3">
                <div className="form-group">
                  <label className="label">Cognitive Domain</label>
                  <select
                    className="input"
                    value={form.domain_id}
                    onChange={(e) =>
                      setForm({ ...form, domain_id: e.target.value })
                    }
                    required
                  >
                    {domains.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label className="label">Difficulty Level</label>
                  <select
                    className="input"
                    value={form.difficulty}
                    onChange={(e) =>
                      setForm({ ...form, difficulty: Number(e.target.value) })
                    }
                  >
                    <option value={1}>Easy (L1)</option>
                    <option value={2}>Medium (L2)</option>
                    <option value={3}>Hard (L3)</option>
                  </select>
                </div>

                <div className="form-group">
                  <label className="label">Time Limit (seconds)</label>
                  <input
                    className="input"
                    type="number"
                    min={15}
                    max={300}
                    value={form.time_limit_seconds}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        time_limit_seconds: Number(e.target.value),
                      })
                    }
                    required
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="label">Question Prompt</label>
                <textarea
                  className="input"
                  rows={3}
                  placeholder="Enter the question statement..."
                  value={form.prompt}
                  onChange={(e) => setForm({ ...form, prompt: e.target.value })}
                  required
                />
              </div>

              <div className="grid-2">
                {OPTION_KEYS.map((key, idx) => (
                  <div key={key} className="form-group">
                    <label className="label">Option {key}</label>
                    <input
                      className="input"
                      type="text"
                      placeholder={`Enter option ${key}`}
                      value={form.options[idx]}
                      onChange={(e) => handleOptionChange(idx, e.target.value)}
                      required
                    />
                  </div>
                ))}
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="label">Correct Option</label>
                  <select
                    className="input"
                    value={form.correct_option_index}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        correct_option_index: Number(e.target.value),
                      })
                    }
                  >
                    {OPTION_KEYS.map((key, idx) => (
                      <option key={key} value={idx}>
                        Option {key}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label className="label">Explanation (optional)</label>
                  <input
                    className="input"
                    type="text"
                    placeholder="Brief reasoning shown after submission"
                    value={form.explanation}
                    onChange={(e) =>
                      setForm({ ...form, explanation: e.target.value })
                    }
                  />
                </div>
              </div>

              <div>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={savingQuestion}
                >
                  <Plus size={16} />
                  <span>
                    {savingQuestion
                      ? "Saving..."
                      : editingId
                      ? "Update Question"
                      : "Add Question"}
                  </span>
                </button>
              </div>
            </form>
          </div>

          <div className="card stack">
            <div className="row-between">
              <h2 className="card-title" style={{ margin: 0 }}>
                Question Bank ({filteredQuestions.length})
              </h2>
              <div className="row" style={{ gap: 10 }}>
                <select
                  className="input"
                  style={{ width: "auto" }}
                  value={domainFilter}
                  onChange={(e) => setDomainFilter(e.target.value)}
                >
                  <option value="all">All Domains</option>
                  {domains.map((d) => (
                    <option key={d.id} value={d.code}>
                      {d.name}
                    </option>
                  ))}
                </select>
                <select
                  className="input"
                  style={{ width: "auto" }}
                  value={levelFilter}
                  onChange={(e) => setLevelFilter(e.target.value)}
                >
                  <option value="all">All Levels</option>
                  <option value="1">Easy (L1)</option>
                  <option value="2">Medium (L2)</option>
                  <option value="3">Hard (L3)</option>
                </select>
              </div>
            </div>

            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Domain</th>
                    <th>Level</th>
                    <th>Prompt</th>
                    <th>Answer</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredQuestions.map((q) => (
                    <tr key={q.id}>
                      <td>{q.domain_name}</td>
                      <td>{DIFFICULTY_LABELS[q.difficulty] || `L${q.difficulty}`}</td>
                      <td style={{ maxWidth: 380 }}>{q.prompt}</td>
                      <td>
                        {OPTION_KEYS[q.correct_option_index]}:{" "}
                        {q.options[q.correct_option_index]}
                      </td>
                      <td>
                        <span
                          className={`badge ${
                            q.is_active ? "badge-emerald" : "badge-slate"
                          }`}
                        >
                          {q.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>
                      <td>
                        <div className="row" style={{ gap: 6 }}>
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            onClick={() => startEditQuestion(q)}
                            title="Edit question"
                          >
                            <Edit2 size={14} />
                          </button>
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            style={{ color: "#dc2626" }}
                            onClick={() => handleDeactivateQuestion(q.id)}
                            title="Deactivate question"
                          >
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}