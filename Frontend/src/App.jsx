import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import PatientDetail from "./pages/PatientDetail";
import NewPatient from "./pages/NewPatient";
import Calculator from "./pages/Calculator";
import ModelInfo from "./pages/ModelInfo";

export default function App() {
  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">🩺 SmartPatient <span>AI</span></div>
        <nav>
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/calculator">Risk calculator</NavLink>
          <NavLink to="/model">Model</NavLink>
        </nav>
      </header>
      <main className="content">
        <div className="card small-text" role="note">
          Public educational demo: use fictional names and synthetic measurements only.
          Do not enter real patient identifiers or medical records. Visitors share this demo database.
        </div>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/patients/new" element={<NewPatient />} />
          <Route path="/patients/:id" element={<PatientDetail />} />
          <Route path="/calculator" element={<Calculator />} />
          <Route path="/model" element={<ModelInfo />} />
          <Route path="*" element={<p>Page not found.</p>} />
        </Routes>
      </main>
      <footer className="footer">
        Decision-support prototype — not a medical device. Scores are model outputs, not diagnoses.
      </footer>
    </div>
  );
}
