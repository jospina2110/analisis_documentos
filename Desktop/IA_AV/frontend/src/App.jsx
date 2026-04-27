import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

import Dashboard from "./components/Dashboard";
import Login from "./components/Login";
import ProtectedRoute from "./components/ProtectedRoute";


// =========================
// MAIN APP
// =========================
function App() {
  return (
    <Router>
      <Routes>

        {/* =========================
            LOGIN
        ========================= */}
        <Route
          path="/login"
          element={<Login />}
        />

        {/* =========================
            PROTECTED DASHBOARD
        ========================= */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />

        {/* =========================
            FALLBACK
        ========================= */}
        <Route
          path="*"
          element={<Navigate to="/" replace />}
        />

      </Routes>
    </Router>
  );
}

export default App;