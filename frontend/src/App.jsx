import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import { AuthProvider, useAuth } from "./context/AuthContext";
import AdminPage from "./pages/AdminPage";
import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import DomainTopicsPage from "./pages/DomainTopicsPage";
import LearnPage from "./pages/LearnPage";
import LessonReaderPage from "./pages/LessonReaderPage";
import ReportPage from "./pages/ReportPage";
import TestPage from "./pages/TestPage";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="center-box">Loading MindMetric...</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  return (
    <div className="app-shell">
      <Navbar />
      {children}
    </div>
  );
}

function StudentRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="center-box">Loading MindMetric...</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  if (user.role === "admin") {
    return <Navigate to="/admin" replace />;
  }
  return (
    <div className="app-shell">
      <Navbar />
      {children}
    </div>
  );
}

function AdminRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="center-box">Loading MindMetric...</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  if (user.role !== "admin") {
    return <Navigate to="/dashboard" replace />;
  }
  return (
    <div className="app-shell">
      <Navbar />
      {children}
    </div>
  );
}

function PublicAuthRoute() {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="center-box">Loading MindMetric...</div>;
  }
  if (user) {
    return (
      <Navigate to={user.role === "admin" ? "/admin" : "/dashboard"} replace />
    );
  }
  return <AuthPage />;
}

function DefaultRedirect() {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="center-box">Loading MindMetric...</div>;
  }
  if (!user) {
    return <Navigate to="/auth" replace />;
  }
  return (
    <Navigate to={user.role === "admin" ? "/admin" : "/dashboard"} replace />
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/auth" element={<PublicAuthRoute />} />
          <Route
            path="/dashboard"
            element={
              <StudentRoute>
                <DashboardPage />
              </StudentRoute>
            }
          />
          <Route
            path="/learn"
            element={
              <StudentRoute>
                <LearnPage />
              </StudentRoute>
            }
          />
          <Route
            path="/learn/domains/:domainId"
            element={
              <StudentRoute>
                <DomainTopicsPage />
              </StudentRoute>
            }
          />
          <Route
            path="/learn/lessons/:lessonId"
            element={
              <StudentRoute>
                <LessonReaderPage />
              </StudentRoute>
            }
          />
          <Route
            path="/test"
            element={
              <StudentRoute>
                <TestPage />
              </StudentRoute>
            }
          />
          <Route
            path="/report/:sessionId"
            element={
              <ProtectedRoute>
                <ReportPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <AdminRoute>
                <AdminPage />
              </AdminRoute>
            }
          />
          <Route path="*" element={<DefaultRedirect />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}