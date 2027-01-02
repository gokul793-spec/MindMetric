import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, Brain, Shield } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function AuthPage() {
  const [mode, setMode] = useState("login"); // "login" | "register" | "admin"
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const { login, register, logout } = useAuth();
  const navigate = useNavigate();

  const isAdminMode = mode === "admin";

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (mode === "register") {
        await register(fullName, email, password);
        navigate("/dashboard");
        return;
      }

      const loggedInUser = await login(email, password);

      if (isAdminMode && loggedInUser?.role !== "admin") {
        await logout();
        setError("This account does not have administrator privileges.");
        return;
      }

      if (loggedInUser?.role === "admin") {
        navigate("/admin");
      } else {
        navigate("/dashboard");
      }
    } catch (err) {
      setError(err.message || "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="auth-wrapper">
      <div className="auth-card">
        <div className="row" style={{ justifyContent: "center" }}>
          <div className="brand" style={{ fontSize: "1.4rem" }}>
            {isAdminMode ? <Shield size={28} /> : <Brain size={28} />}
            <span>MindMetric</span>
          </div>
        </div>
        <p
          className="page-subtitle"
          style={{ textAlign: "center", marginTop: 8 }}
        >
          {isAdminMode
            ? "Administrator Portal Sign In"
            : "AI-Driven Adaptive Cognitive Assessment Platform"}
        </p>

        {!isAdminMode ? (
          <div className="auth-tabs">
            <button
              type="button"
              className={`auth-tab ${mode === "login" ? "active" : ""}`}
              onClick={() => {
                setMode("login");
                setError("");
              }}
            >
              Sign In
            </button>
            <button
              type="button"
              className={`auth-tab ${mode === "register" ? "active" : ""}`}
              onClick={() => {
                setMode("register");
                setError("");
              }}
            >
              Create Account
            </button>
          </div>
        ) : (
          <div
            className="row"
            style={{ justifyContent: "center", margin: "14px 0 18px" }}
          >
            <span className="badge badge-indigo">
              <Shield size={13} />
              <span>Admin Access Only</span>
            </span>
          </div>
        )}

        <form className="stack" onSubmit={handleSubmit}>
          {error && <div className="alert-error">{error}</div>}

          {mode === "register" && (
            <div className="form-group">
              <label className="label" htmlFor="fullName">
                Full Name
              </label>
              <input
                id="fullName"
                className="input"
                type="text"
                placeholder="Enter your full name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>
          )}

          <div className="form-group">
            <label className="label" htmlFor="email">
              {isAdminMode ? "Admin Email Address" : "Email Address"}
            </label>
            <input
              id="email"
              className="input"
              type="email"
              placeholder={
                isAdminMode
                  ? "admin@mindmetric.test"
                  : "student1@mindmetric.test"
              }
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="label" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              className="input"
              type="password"
              placeholder="Minimum 8 characters"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={mode === "register" ? 8 : 1}
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-full"
            disabled={submitting}
          >
            {submitting
              ? "Please wait..."
              : isAdminMode
              ? "Sign In to Admin Portal"
              : mode === "login"
              ? "Sign In"
              : "Register & Continue"}
          </button>
        </form>

        <div
          style={{
            marginTop: 18,
            paddingTop: 16,
            borderTop: "1px solid var(--border)",
            textAlign: "center",
          }}
        >
          {!isAdminMode ? (
            <button
              type="button"
              className="btn btn-secondary btn-full"
              onClick={() => {
                setMode("admin");
                setError("");
              }}
            >
              <Shield size={15} />
              <span>Admin Login</span>
            </button>
          ) : (
            <button
              type="button"
              className="btn btn-secondary btn-full"
              onClick={() => {
                setMode("login");
                setError("");
              }}
            >
              <ArrowLeft size={15} />
              <span>Back to Student Login</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}