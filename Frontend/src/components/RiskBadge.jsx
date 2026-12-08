import { RISK } from "../utils";

export default function RiskBadge({ level }) {
  if (!level) return <span className="badge badge-none">No data</span>;
  const r = RISK[level];
  return (
    <span className="badge" style={{ background: r.bg, color: r.color }}>
      {r.label}
    </span>
  );
}
