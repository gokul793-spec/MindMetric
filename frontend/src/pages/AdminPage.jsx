import { useEffect, useState } from "react";
import { Edit2, Plus, RotateCcw, Trash2 } from "lucide-react";
import { apiRequest } from "../api/client";

const EMPTY_FORM = {
  domain_id: "",
  prompt: "",
  options: ["", "", "", ""],
  correct_option_index: 0,
  difficulty: 2,
  time_limit_seconds: 60,
  explanation: "",
};

const DIFFICULTY_LABEL = { 1: "Easy (L1)", 2: "Medium (L2)", 3: "Hard (L3)" };
const OPTION_KEYS = ["A", "B", "C", "D"];

export default function AdminPage() {
  const [domains, setDomains] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [filterDomain, setFilterDomain] = useState("");
  const [filterDiff, setFilterDiff] = useState("");
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadAll() {
    try {
      const [domainList, questionList] = await Promise.all([
        apiRequest("/admin/domains"),
        apiRequest("/admin/questions?include_inactive=true"),
      ]);
      setDomains(domainList);
      setQuestions(questionList);
      setForm((prev) => ({
        ...prev,
        domain_id: prev.domain_id || domainList[0]?.id || "",
      }));
    } catch (err) {
      setError(err.message || "Failed to load question bank");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  function updateOption(idx, value) {
    setForm((prev) => {
      const next = [...prev.options];
      next[idx] = value;
      return { ...prev, options: next };
    });
  }

  function startEdit(q) {
    setEditingId(q.id);
    setForm({
      domain_id: q.domain_id,
      prompt: q.prompt,
      options: [...q.options],
      correct_option_index: q.correct_option_index,
      difficulty: q.difficulty,
      time_limit_seconds: q.time_limit_seconds,
      explanation: q.explanation || "",
    });
    setError("");
    setMessage("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function resetForm() {
    setEditingId(null);
    setForm({
      ...EMPTY_FORM,
      domain_id: domains[0]?.id || "",
    });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");

    const payload = {
      domain_id: form.domain_id,
      prompt: form.prompt,
      options: form.options,
      correct_option_index: Number(form.correct_option_index),
      difficulty: Number(form.difficulty),
      time_limit_seconds: Number(form.time_limit_seconds),
      explanation: form.explanation.trim() || null,
    };

    try {
      if (editingId) {
        await apiRequest(`/admin/questions/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setMessage("Question updated successfully.");
      } else {
        await apiRequest("/admin/questions", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setMessage("New question added to Neon.");
      }
      resetForm();
      await loadAll();
    } catch (err) {
      setError(err.message || "Could not save question");
    } finally {
      setSaving(false);
    }
  }

  async function handleDeactivate(id) {
    setError("");
    setMessage("");
    try {
      await apiRequest(`/admin/questions/${id}`, { method: "DELETE" });
      setMessage("Question deactivated.");
      await loadAll();
    } catch (err) {
      setError(err.message || "Could not deactivate question");
    }
  }

  async function handleReactivate(id) {
    setError("");
    setMessage("");
    try {
      await apiRequest(`/admin/questions/${id}`, {
        method: "PUT",
        body: JSON.stringify({ is_active: true }),
      });
      setMessage("Question reactivated.");
      await loadAll();
    } catch (err) {
      setError(err.message || "Could not reactivate question");
    }
  }

  const visibleQuestions = questions.filter((q) => {
    if (filterDomain && q.domain_code !== filterDomain) return false;
    if (filterDiff && q.difficulty !== Number(filterDiff)) return false;
    return true;
  });

  if (loading) {
    return <div className="center-box">Loading admin question bank...</div>;
  }

  return (
    <div className="container stack">
      <div className="page-header">
        <div>
          <h1 className="page-title">Admin Question Bank</h1>
          <p className="page-subtitle">
            Add, edit, or toggle questions across all cognitive domains and difficulty levels.
          </p>
        </div>
      </div>

      <div className="grid-4">
        {domains.map((d) => (
          <div key={d.id} className="card">
            <div className="stat-label">{d.code.replace("_", " ")}</div>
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
              onClick={resetForm}
            >
              Cancel Edit
            </button>
          )}
        </div>

        <form className="stack" onSubmit={handleSubmit}>
          {error && <div className="alert-error">{error}</div>}
          {message && <div className="alert-success">{message}</div>}

          <div className="grid-3">
            <div className="form-group">
              <label className="label" htmlFor="domain">
                Cognitive Domain
              </label>
              <select
                id="domain"
                className="select"
                value={form.domain_id}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, domain_id: e.target.value }))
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
              <label className="label" htmlFor="difficulty">
                Difficulty Level
              </label>
              <select
                id="difficulty"
                className="select"
                value={form.difficulty}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    difficulty: Number(e.target.value),
                  }))
                }
              >
                <option value={1}>Easy (L1)</option>
                <option value={2}>Medium (L2)</option>
                <option value={3}>Hard (L3)</option>
              </select>
            </div>

            <div className="form-group">
              <label className="label" htmlFor="timeLimit">
                Time Limit (seconds)
              </label>
              <input
                id="timeLimit"
                className="input"
                type="number"
                min={15}
                max={300}
                value={form.time_limit_seconds}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    time_limit_seconds: Number(e.target.value),
                  }))
                }
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label className="label" htmlFor="prompt">
              Question Prompt
            </label>
            <textarea
              id="prompt"
              className="textarea"
              placeholder="Enter the question statement..."
              value={form.prompt}
              onChange={(e) =>
                setForm((prev) => ({ ...prev, prompt: e.target.value }))
              }
              required
              minLength={10}
            />
          </div>

          <div className="grid-2">
            {OPTION_KEYS.map((key, idx) => (
              <div key={key} className="form-group">
                <label className="label" htmlFor={`opt-${idx}`}>
                  Option {key}
                </label>
                <input
                  id={`opt-${idx}`}
                  className="input"
                  type="text"
                  placeholder={`Enter option ${key}`}
                  value={form.options[idx]}
                  onChange={(e) => updateOption(idx, e.target.value)}
                  required
                />
              </div>
            ))}
          </div>

          <div className="grid-2">
            <div className="form-group">
              <label className="label" htmlFor="correctIndex">
                Correct Option
              </label>
              <select
                id="correctIndex"
                className="select"
                value={form.correct_option_index}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    correct_option_index: Number(e.target.value),
                  }))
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
              <label className="label" htmlFor="explanation">
                Explanation (optional)
              </label>
              <input
                id="explanation"
                className="input"
                type="text"
                placeholder="Brief reasoning shown after submission"
                value={form.explanation}
                onChange={(e) =>
                  setForm((prev) => ({ ...prev, explanation: e.target.value }))
                }
              />
            </div>
          </div>

          <div className="row">
            <button
              type="submit"
              className="btn btn-primary"
              disabled={saving}
            >
              <Plus size={16} />
              <span>
                {saving
                  ? "Saving..."
                  : editingId
                  ? "Update Question"
                  : "Add Question"}
              </span>
            </button>
          </div>
        </form>
      </div>

      <div className="card">
        <div className="row-between" style={{ marginBottom: 16 }}>
          <h2 className="card-title" style={{ margin: 0 }}>
            Question Bank ({visibleQuestions.length})
          </h2>
          <div className="row">
            <select
              className="select"
              style={{ width: "auto" }}
              value={filterDomain}
              onChange={(e) => setFilterDomain(e.target.value)}
            >
              <option value="">All Domains</option>
              {domains.map((d) => (
                <option key={d.id} value={d.code}>
                  {d.name}
                </option>
              ))}
            </select>

            <select
              className="select"
              style={{ width: "auto" }}
              value={filterDiff}
              onChange={(e) => setFilterDiff(e.target.value)}
            >
              <option value="">All Levels</option>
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
              {visibleQuestions.map((q) => (
                <tr key={q.id}>
                  <td>{q.domain_name}</td>
                  <td>{DIFFICULTY_LABEL[q.difficulty]}</td>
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
                    <div className="row">
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => startEdit(q)}
                      >
                        <Edit2 size={14} />
                      </button>
                      {q.is_active ? (
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDeactivate(q.id)}
                        >
                          <Trash2 size={14} />
                        </button>
                      ) : (
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => handleReactivate(q.id)}
                        >
                          <RotateCcw size={14} />
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}