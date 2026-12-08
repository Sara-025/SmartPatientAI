import { useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api";
import { useAsync } from "../hooks";
import RiskBadge from "../components/RiskBadge";
import Verdict from "../components/Verdict";
import ContributionChart from "../components/ContributionChart";
import VitalsTiles from "../components/VitalsTiles";
import ObservationFields from "../components/ObservationFields";
import ErrorBox from "../components/ErrorBox";
import { EMPTY_OBS, PRESETS, fmt, fmtTime, pct, toPayload } from "../utils";

const VITAL_TABS = [
  ["heart_rate", "Heart rate"],
  ["respiratory_rate", "Resp. rate"],
  ["spo2_pct", "SpO₂"],
  ["temperature_c", "Temp"],
  ["systolic_bp", "Systolic BP"],
  ["lactate", "Lactate"],
];

export default function PatientDetail() {
  const { id } = useParams();
  const nav = useNavigate();
  const { data: p, error, reload } = useAsync(() => api.patient(id), [id], 15000);
  const [selected, setSelected] = useState(null);
  const [tab, setTab] = useState("heart_rate");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_OBS);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");

  const obs = p?.observations || [];
  const latest = obs[obs.length - 1];
  const current = obs.find((o) => o.id === selected) || latest;
  const series = useMemo(() => obs.map((o) => ({ ...o, scorePct: Math.round(o.score * 100) })), [obs]);

  const setField = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    setFormError("");
    try {
      const created = await api.addObservation(id, toPayload(form));
      setSelected(created.id);
      setShowForm(false);
      setForm(EMPTY_OBS);
      reload();
    } catch (err) {
      setFormError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function remove() {
    if (!window.confirm(`Delete ${p.name} and all observations?`)) return;
    await api.deletePatient(id);
    nav("/");
  }

  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!p) return <p className="muted">Loading…</p>;

  return (
    <div>
      <Link to="/" className="back">← Ward overview</Link>
      <div className="page-head">
        <div>
          <h1>{p.name} {latest && <RiskBadge level={latest.risk_level} />}</h1>
          <p className="muted">
            {p.age} y · {p.gender === "F" ? "Female" : "Male"} · {p.admission_type} admission · comorbidity index {p.comorbidity_index}
            {p.bed ? ` · bed ${p.bed}` : ""} · admitted {fmtTime(p.admitted_at)}
          </p>
        </div>
        <div className="row gap">
          <button className="btn primary" onClick={() => setShowForm((s) => !s)}>
            {showForm ? "Cancel" : "+ Add observation"}
          </button>
          <button className="btn danger-outline" onClick={remove}>Delete</button>
        </div>
      </div>

      {showForm && (
        <form className="card" onSubmit={submit}>
          <div className="row between">
            <h3>New observation</h3>
            <div className="row gap">
              <button type="button" className="btn small" onClick={() => setForm(PRESETS.stable)}>Fill: stable</button>
              <button type="button" className="btn small" onClick={() => setForm(PRESETS.deteriorating)}>Fill: deteriorating</button>
            </div>
          </div>
          <ObservationFields form={form} onChange={setField} />
          <ErrorBox message={formError} />
          <button className="btn primary" disabled={saving}>{saving ? "Scoring…" : "Save & score"}</button>
        </form>
      )}

      {!latest ? (
        <div className="card empty"><p className="muted">No observations yet. Add the first set of vitals to get a risk score.</p></div>
      ) : (
        <>
          <Verdict yes={current.flagged} reliability={p.reliability} hour={current.hour_from_admission} />

          <div className="grid-2">
            <div className="card risk-hero">
              <div className="muted">Risk score</div>
              <div className="risk-hero-score" style={{ color: current.flagged ? "#dc2626" : "#16a34a" }}>
                {pct(current.score)}<small>/100</small>
              </div>
              <RiskBadge level={current.risk_level} />
              <p className="small-text muted">
                {current.flagged
                  ? `Above the alert threshold (${pct(p.threshold)}). Clinical review recommended.`
                  : `Below the alert threshold (${pct(p.threshold)}).`}
              </p>
              <p className="small-text muted">The score is a model output, not a calibrated probability.</p>
            </div>
            <div className="card">
              <h3>Latest readings</h3>
              <VitalsTiles obs={current} />
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h3>Risk score over time</h3>
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={series} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis dataKey="hour_from_admission" tickFormatter={(v) => `${Math.round(v)}h`} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip formatter={(v) => [`${v}`, "Risk score"]} labelFormatter={(h) => `Hour ${Math.round(h)}`} />
                  <ReferenceLine y={Math.round(p.threshold * 100)} stroke="#dc2626" strokeDasharray="5 4" label={{ value: "alert", fill: "#dc2626", fontSize: 11, position: "insideTopRight" }} />
                  <Line type="monotone" dataKey="scorePct" stroke="#2563eb" strokeWidth={2.5} dot={false} activeDot={{ r: 5 }} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <div className="row between">
                <h3>Trends</h3>
                <div className="chips">
                  {VITAL_TABS.map(([k, l]) => (
                    <button key={k} className={`chip ${tab === k ? "active" : ""}`} onClick={() => setTab(k)}>{l}</button>
                  ))}
                </div>
              </div>
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={series} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis dataKey="hour_from_admission" tickFormatter={(v) => `${Math.round(v)}h`} />
                  <YAxis domain={["auto", "auto"]} />
                  <Tooltip labelFormatter={(h) => `Hour ${Math.round(h)}`} />
                  <Line type="monotone" dataKey={tab} stroke="#0f766e" strokeWidth={2.5} dot={false} connectNulls isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h3>Why this score?</h3>
            <p className="muted small-text">
              Contribution of each input to the score compared with an average patient (exact for this linear model).
              Showing the 8 largest factors.
            </p>
            <ContributionChart contributions={current.contributions} />
          </div>

          <div className="card">
            <h3>Observation history <span className="muted small-text">— click a row to explain it</span></h3>
            <div className="table-wrap">
              <table className="compact">
                <thead>
                  <tr><th>Hour</th><th>Score</th><th>Level</th><th>HR</th><th>RR</th><th>SpO₂</th><th>Temp</th><th>SBP</th><th>O₂</th><th>Lactate</th></tr>
                </thead>
                <tbody>
                  {[...obs].reverse().map((o) => (
                    <tr key={o.id} className={`clickable ${o.id === current.id ? "selected" : ""}`} onClick={() => setSelected(o.id)}>
                      <td>{Math.round(o.hour_from_admission)}</td>
                      <td><b>{pct(o.score)}</b></td>
                      <td><RiskBadge level={o.risk_level} /></td>
                      <td>{fmt(o.heart_rate, 0)}</td><td>{fmt(o.respiratory_rate, 0)}</td><td>{fmt(o.spo2_pct)}</td>
                      <td>{fmt(o.temperature_c)}</td><td>{fmt(o.systolic_bp, 0)}</td>
                      <td>{o.oxygen_device}</td><td>{fmt(o.lactate)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
