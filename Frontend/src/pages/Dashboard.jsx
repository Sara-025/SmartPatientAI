import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAsync } from "../hooks";
import RiskBadge from "../components/RiskBadge";
import ScoreBar from "../components/ScoreBar";
import ErrorBox from "../components/ErrorBox";
import { RISK, fmtTime } from "../utils";

const LEVELS = ["critical", "high", "moderate", "low"];

export default function Dashboard() {
  const [level, setLevel] = useState("");
  const [search, setSearch] = useState("");
  const [seeding, setSeeding] = useState(false);
  const [seedError, setSeedError] = useState("");

  const summary = useAsync(() => api.dashboard(), [], 15000);
  const list = useAsync(() => api.patients({ level, search }), [level, search], 15000);

  const patients = list.data || [];
  const threshold = summary.data?.threshold;
  const empty = summary.data && summary.data.total_patients === 0;

  async function loadDemo() {
    setSeeding(true);
    setSeedError("");
    try {
      await api.seedDemo(25);
      summary.reload();
      list.reload();
    } catch (e) {
      setSeedError(e.message);
    } finally {
      setSeeding(false);
    }
  }

  const kpis = useMemo(() => {
    const d = summary.data;
    if (!d) return [];
    return [
      { label: "Patients monitored", value: d.total_patients },
      { label: "Predicted to deteriorate", value: d.flagged, hint: "in the next 12 h", tone: d.flagged ? "danger" : "" },
      { label: "Critical", value: d.by_level.critical, tone: d.by_level.critical ? "danger" : "" },
      { label: "Mean risk score", value: d.mean_score != null ? Math.round(d.mean_score * 100) : "—", hint: "0–100" },
    ];
  }, [summary.data]);

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>Ward overview</h1>
          <p className="muted">Predicted risk of clinical deterioration within the next 12 hours. Auto-refreshes every 15 s.</p>
        </div>
        <div className="row gap">
          <Link to="/patients/new" className="btn primary">+ Add demo patient</Link>
          <button className="btn" onClick={loadDemo} disabled={seeding}>
            {seeding ? "Generating…" : "Generate synthetic demo data"}
          </button>
        </div>
      </div>

      <ErrorBox message={summary.error || list.error || seedError} onRetry={() => { summary.reload(); list.reload(); }} />

      <div className="kpis">
        {kpis.map((k) => (
          <div className={`card kpi ${k.tone}`} key={k.label}>
            <div className="kpi-value">{k.value}</div>
            <div className="kpi-label">{k.label}</div>
            {k.hint && <div className="muted small-text">{k.hint}</div>}
          </div>
        ))}
      </div>

      {summary.data && !empty && (
        <div className="card">
          <div className="dist">
            {LEVELS.map((l) => {
              const n = summary.data.by_level[l];
              if (!n) return null;
              return (
                <div key={l} className="dist-seg" style={{ flex: n, background: RISK[l].bg, color: RISK[l].color }}>
                  {RISK[l].label} · {n}
                </div>
              );
            })}
          </div>
        </div>
      )}

      <div className="card">
        <div className="toolbar">
          <input className="search" placeholder="Search demo name or bed…" value={search} onChange={(e) => setSearch(e.target.value)} />
          <div className="chips">
            <button className={`chip ${level === "" ? "active" : ""}`} onClick={() => setLevel("")}>All</button>
            {LEVELS.map((l) => (
              <button key={l} className={`chip ${level === l ? "active" : ""}`} onClick={() => setLevel(l)}>
                {RISK[l].label}
              </button>
            ))}
          </div>
        </div>

        {empty ? (
          <div className="empty">
            <h3>No demo patients yet</h3>
            <p className="muted">Generate fictional patient records to explore the dashboard and 12-hour risk predictions.</p>
            <button className="btn primary" onClick={loadDemo} disabled={seeding}>
              {seeding ? "Generating…" : "Generate synthetic demo data"}
            </button>
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Patient</th><th>Bed</th><th>Age / Sex</th><th>Hour</th><th>Deterioration in 12 h?</th>
                  <th style={{ width: 200 }}>Risk score</th><th>Level</th><th>Trend</th><th>Main drivers</th><th>Updated</th>
                </tr>
              </thead>
              <tbody>
                {patients.map((p) => (
                  <tr key={p.id} className={p.latest?.flagged ? "row-flag" : ""}>
                    <td><Link to={`/patients/${p.id}`} className="link">{p.name}</Link></td>
                    <td>{p.bed || "—"}</td>
                    <td>{p.age} / {p.gender}</td>
                    <td>{p.latest ? `${Math.round(p.latest.hour_from_admission)} h` : "—"}</td>
                    <td>{p.latest ? <span className={`answer ${p.latest.flagged ? "yes" : "no"}`}>{p.latest.flagged ? "Yes" : "No"}</span> : "—"}</td>
                    <td>{p.latest ? <ScoreBar score={p.latest.score} level={p.latest.risk_level} threshold={threshold} /> : <span className="muted">No observations</span>}</td>
                    <td><RiskBadge level={p.latest?.risk_level} /></td>
                    <td>
                      {p.latest?.trend != null && (
                        <span className={p.latest.trend > 0.005 ? "trend up" : p.latest.trend < -0.005 ? "trend down" : "trend"}>
                          {p.latest.trend > 0.005 ? "▲" : p.latest.trend < -0.005 ? "▼" : "▬"} {Math.abs(Math.round(p.latest.trend * 100))}
                        </span>
                      )}
                    </td>
                    <td className="small-text">{p.latest?.top_drivers.join(", ")}</td>
                    <td className="small-text muted">{p.latest ? fmtTime(p.latest.recorded_at) : ""}</td>
                  </tr>
                ))}
                {!patients.length && !list.loading && (
                  <tr><td colSpan="10" className="muted center">No patients match your filters.</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
