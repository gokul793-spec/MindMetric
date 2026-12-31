import { Link, useLocation, useNavigate } from "react-router-dom";
import { Brain, LayoutDashboard, LogOut, Shield } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/auth");
  }

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link to="/dashboard" className="brand">
          <Brain size={24} />
          <span>MindMetric</span>
        </Link>

        <nav className="nav-links">
          <Link
            to="/dashboard"
            className={`nav-link ${
              location.pathname === "/dashboard" ? "active" : ""
            }`}
          >
            <LayoutDashboard size={17} />
            <span>Dashboard</span>
          </Link>

          {user?.role === "admin" && (
            <Link
              to="/admin"
              className={`nav-link ${
                location.pathname === "/admin" ? "active" : ""
              }`}
            >
              <Shield size={17} />
              <span>Admin</span>
            </Link>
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