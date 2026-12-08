import { fmt, isAbnormal } from "../utils";

const TILES = [
  ["heart_rate", "Heart rate", "bpm"],
  ["respiratory_rate", "Resp. rate", "/min"],
  ["spo2_pct", "SpO₂", "%"],
  ["temperature_c", "Temp", "°C"],
  ["systolic_bp", "Systolic BP", "mmHg"],
  ["lactate", "Lactate", "mmol/L"],
];

export default function VitalsTiles({ obs }) {
  return (
    <div className="tiles">
      {TILES.map(([k, label, unit]) => (
        <div className={`tile ${isAbnormal(k, obs[k]) ? "abnormal" : ""}`} key={k}>
          <div className="tile-label">{label}</div>
          <div className="tile-value">
            {fmt(obs[k], 1)} <small>{unit}</small>
          </div>
        </div>
      ))}
      <div className="tile">
        <div className="tile-label">Oxygen</div>
        <div className="tile-value">
          {obs.oxygen_device === "none" ? "Room air" : obs.oxygen_device.toUpperCase()}
          {obs.oxygen_flow ? <small> {fmt(obs.oxygen_flow)} L/min</small> : null}
        </div>
      </div>
    </div>
  );
}
