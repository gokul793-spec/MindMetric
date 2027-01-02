import { Link, useLocation, useNavigate } from "react-router-dom";
import { BookOpen, Brain, LayoutDashboard, LogOut, Shield } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const isAdmin = user?.role === "admin";

  async function handleLogout() {
    await logout();
    navigate("/auth");
  }

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link to={isAdmin ? "/admin" : "/dashboard"} className="brand">
          <Brain size={24} />
          <span>MindMetric</span>
        </Link>

        <nav className="nav-links">
          {isAdmin ? (
            <Link
              to="/admin"
              className={`nav-link ${
                location.pathname.startsWith("/admin") ? "active" : ""
              }`}
            >
              <Shield size={17} />
              <span>Admin Portal</span>
            </Link>
          ) : (
            <>
              <Link
                to="/dashboard"
                className={`nav-link ${
                  location.pathname === "/dashboard" ? "active" : ""
                }`}
              >
                <LayoutDashboard size={17} />
                <span>Dashboard</span>
              </Link>

              <Link
                to="/learn"
                className={`nav-link ${
                  location.pathname.startsWith("/learn") ? "active" : ""
                }`}
              >
                <BookOpen size={17} />
                <span>Learn</span>
              </Link>
            </>
          )}
        </nav>

        <div className="nav-user">
          <span>{user?.full_name}</span>
          <span className="badge badge-indigo">{user?.role}</span>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={handleLogout}
          >
            <LogOut size={15} />
            <span>Logout</span>
          </button>
        </div>
      </div>
    </header>
  );
}