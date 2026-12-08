import { fmt } from "../utils";

/**
 * Diverging bar chart of per-feature contributions to the risk score.
 * Red = pushes risk up, green = pushes risk down (relative to an average patient).
 */
export default function ContributionChart({ contributions, top = 8 }) {
  if (!contributions?.length) return null;
  const items = contributions.slice(0, top);
  const max = Math.max(...items.map((c) => Math.abs(c.contribution)), 0.01);
  return (
    <div className="contrib">
      {items.map((c) => {
        const w = (Math.abs(c.contribution) / max) * 50;
        const up = c.contribution > 0;
        return (
          <div className="contrib-row" key={c.feature}>
            <div className="contrib-label">
              {c.label}
              <span className="muted">
                {" "}
                {typeof c.value === "number" ? fmt(c.value, 2) : c.value ?? "imputed"} {c.value != null ? c.unit : ""}
              </span>
            </div>
            <div className="contrib-bar">
              <div className="contrib-axis" />
              <div
                className={`contrib-fill ${up ? "up" : "down"}`}
                style={up ? { left: "50%", width: `${w}%` } : { right: "50%", width: `${w}%` }}
              />
            </div>
            <div className={`contrib-val ${up ? "up" : "down"}`}>
              {up ? "+" : ""}
              {c.contribution.toFixed(2)}
            </div>
          </div>
        );
      })}
      <div className="contrib-legend">
        <span>◀ lowers risk</span>
        <span>raises risk ▶</span>
      </div>
    </div>
  );
}
