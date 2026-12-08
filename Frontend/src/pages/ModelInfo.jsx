import { api } from "../api";
import { useAsync } from "../hooks";
import ErrorBox from "../components/ErrorBox";
import { RISK } from "../utils";

const METRICS = [
  ["Recall", "Recall", "Deteriorations caught"],
  ["Precision", "Precision", "Alerts that were real"],
  ["Specificity", "Specificity", "Stable observations correctly left alone"],
  ["ROC-AUC", "ROC-AUC", "Ranking quality"],
  ["PR-AUC", "PR-AUC", "Ranking quality on rare events"],
  ["F2-score", "F2-score", "Recall-weighted F-score"],
];

export default function ModelInfo() {
  const { data: m, error, reload } = useAsync(() => api.model(), []);
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!m) return <p className="muted">Loading…</p>;
  const cm = m.confusion_matrix;

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>About the model</h1>
          <p className="muted">{m.name} · predicts: {m.target.toLowerCase()}</p>
        </div>
      </div>

      {m.metrics && (
        <div className="kpis">
          {METRICS.map(([key, label, hint]) => (
            <div className="card kpi" key={key}>
              <div className="kpi-value">{(m.metrics[key] * 100).toFixed(1)}<small>%</small></div>
              <div className="kpi-label">{label}</div>
              <div className="muted small-text">{hint}</div>
            </div>
          ))}
        </div>
      )}

      <div className="grid-2">
        <div className="card">
          <h3>Risk tiers</h3>
          <p className="muted small-text">Alert threshold: {m.threshold} (tuned for ≥ 80% recall).</p>
          <table className="compact">
            <tbody>
              {Object.entries(m.tiers).map(([k, range]) => (
                <tr key={k}>
                  <td><span className="badge" style={{ background: RISK[k].bg, color: RISK[k].color }}>{RISK[k].label}</span></td>
                  <td>score {range}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="small-text muted">{m.score_note}</p>
        </div>

        {cm && (
          <div className="card">
            <h3>Confusion matrix (held-out test set)</h3>
            <table className="compact cm">
              <thead>
                <tr><th></th><th>Predicted stable</th><th>Predicted deterioration</th></tr>
              </thead>
              <tbody>
                {cm.rows.map((r) => (
                  <tr key={r.label}>
                    <th>{r.label.replace("Actual_", "Actual: ").replace(/_/g, " ")}</th>
                    {r.values.map((v, i) => <td key={i}>{v.toLocaleString()}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="card">
        <h3>Inputs used ({m.features.length})</h3>
        <div className="chips">{m.features.map((f) => <span className="chip static" key={f.name}>{f.name}</span>)}</div>
        <h3 style={{ marginTop: 20 }}>Limitations</h3>
        <ul className="small-text">
          <li><b>Decision support only.</b> SmartPatient AI is a research prototype, not a certified medical device; it must not replace clinical judgement.</li>
          <li>Precision is about 32% at the chosen threshold: roughly two in three alerts are false alarms — the trade-off made to catch more real deteriorations.</li>
          <li>Each score uses a single set of readings; trends over time are shown to the clinician but not modelled.</li>
          <li>Trained on a single hourly dataset; performance on other hospitals or populations is unknown. Inputs outside the training ranges trigger a warning.</li>
        </ul>
      </div>
    </div>
  );
}
