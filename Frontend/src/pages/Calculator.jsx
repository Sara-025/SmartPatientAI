import { useState } from "react";
import { api } from "../api";
import ContributionChart from "../components/ContributionChart";
import ErrorBox from "../components/ErrorBox";
import ObservationFields from "../components/ObservationFields";
import PatientFields from "../components/PatientFields";
import RiskBadge from "../components/RiskBadge";
import ScoreBar from "../components/ScoreBar";
import Verdict from "../components/Verdict";
import { PRESETS, pct, toPayload } from "../utils";

export default function Calculator() {
  const [patient, setPatient] = useState({ age: "65", gender: "F", comorbidity_index: "2", admission_type: "ED" });
  const [obs, setObs] = useState(PRESETS.stable);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(
        await api.predict({
          ...toPayload(obs),
          age: Number(patient.age),
          gender: patient.gender,
          comorbidity_index: Number(patient.comorbidity_index || 0),
          admission_type: patient.admission_type,
        })
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>Risk calculator</h1>
          <p className="muted">Score a hypothetical set of readings. Nothing is saved.</p>
        </div>
      </div>
      <div className="grid-calc">
        <form className="card" onSubmit={submit}>
          <div className="row between">
            <h3>Inputs</h3>
            <div className="row gap">
              <button type="button" className="btn small" onClick={() => setObs(PRESETS.stable)}>Example: stable</button>
              <button type="button" className="btn small" onClick={() => setObs(PRESETS.deteriorating)}>Example: deteriorating</button>
            </div>
          </div>
          <div className="form-section">Patient</div>
          <PatientFields form={patient} onChange={(k, v) => setPatient((s) => ({ ...s, [k]: v }))} />
          <ObservationFields form={obs} onChange={(k, v) => setObs((s) => ({ ...s, [k]: v }))} />
          <ErrorBox message={error} />
          <button className="btn primary" disabled={loading}>{loading ? "Scoring…" : "Calculate risk"}</button>
        </form>

        <div className="card sticky">
          <h3>Result</h3>
          {!result ? (
            <p className="muted">Enter readings and press “Calculate risk”.</p>
          ) : (
            <>
              <Verdict yes={result.will_deteriorate} reliability={result.reliability} />
              <div className="risk-hero-score" style={{ color: result.flagged ? "#dc2626" : "#16a34a" }}>
                {pct(result.score)}<small>/100</small>
              </div>
              <RiskBadge level={result.risk_level} />
              <div style={{ margin: "12px 0" }}>
                <ScoreBar score={result.score} level={result.risk_level} threshold={result.threshold} />
              </div>
              <p className="small-text muted">
                {result.flagged ? "Above" : "Below"} the alert threshold ({pct(result.threshold)}). Horizon: next {result.horizon_hours} h.
              </p>
              {result.warnings.map((w) => <div key={w} className="alert warn">{w}</div>)}
              <h4>Main factors</h4>
              <ContributionChart contributions={result.contributions} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
