import { RISK, pct } from "../utils";

/** Horizontal score bar with a tick at the model's alert threshold. */
export default function ScoreBar({ score, level, threshold }) {
  const color = RISK[level]?.bg === RISK.critical.bg ? RISK.critical.bg : RISK[level]?.color;
  return (
    <div className="scorebar" title={`Score ${score.toFixed(3)}`}>
      <div className="scorebar-track">
        <div className="scorebar-fill" style={{ width: `${score * 100}%`, background: color }} />
        {threshold != null && <div className="scorebar-tick" style={{ left: `${threshold * 100}%` }} />}
      </div>
      <span className="scorebar-num">{pct(score)}</span>
    </div>
  );
}
