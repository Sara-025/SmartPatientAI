export const RISK = {
  low: { label: "Low", color: "#16a34a", bg: "#dcfce7" },
  moderate: { label: "Moderate", color: "#b45309", bg: "#fef3c7" },
  high: { label: "High", color: "#dc2626", bg: "#fee2e2" },
  critical: { label: "Critical", color: "#fff", bg: "#991b1b" },
};

// Input definitions shared by every form (calculator, new patient, add observation).
export const VITAL_FIELDS = [
  { key: "heart_rate", label: "Heart rate", unit: "bpm", min: 20, max: 250, step: 1, required: true },
  { key: "respiratory_rate", label: "Respiratory rate", unit: "/min", min: 4, max: 60, step: 1, required: true },
  { key: "spo2_pct", label: "SpO₂", unit: "%", min: 50, max: 100, step: 0.1, required: true },
  { key: "temperature_c", label: "Temperature", unit: "°C", min: 30, max: 45, step: 0.1, required: true },
  { key: "systolic_bp", label: "Systolic BP", unit: "mmHg", min: 40, max: 260, step: 1, required: true },
  { key: "diastolic_bp", label: "Diastolic BP", unit: "mmHg", min: 20, max: 150, step: 1, required: true },
  { key: "oxygen_flow", label: "Oxygen flow", unit: "L/min", min: 0, max: 80, step: 0.5 },
  { key: "mobility_score", label: "Mobility (0–4)", unit: "", min: 0, max: 4, step: 1 },
];
export const LAB_FIELDS = [
  { key: "wbc_count", label: "WBC", unit: "×10⁹/L", min: 0, max: 100, step: 0.1 },
  { key: "lactate", label: "Lactate", unit: "mmol/L", min: 0, max: 30, step: 0.1 },
  { key: "creatinine", label: "Creatinine", unit: "mg/dL", min: 0, max: 20, step: 0.1 },
  { key: "crp_level", label: "CRP", unit: "mg/L", min: 0, max: 500, step: 1 },
  { key: "hemoglobin", label: "Hemoglobin", unit: "g/dL", min: 3, max: 20, step: 0.1 },
];
export const OBS_KEYS = [...VITAL_FIELDS, ...LAB_FIELDS].map((f) => f.key);

// Generic adult reference ranges — for visual highlighting only, NOT clinical thresholds.
export const REFERENCE = {
  heart_rate: [50, 100],
  respiratory_rate: [12, 20],
  spo2_pct: [94, 100],
  temperature_c: [36.1, 37.8],
  systolic_bp: [90, 140],
  lactate: [0, 2],
};
export const isAbnormal = (key, v) => {
  const r = REFERENCE[key];
  return r && v != null && (v < r[0] || v > r[1]);
};

export const EMPTY_OBS = {
  hour_from_admission: "", oxygen_device: "none",
  ...Object.fromEntries(OBS_KEYS.map((k) => [k, ""])),
};

export const PRESETS = {
  stable: {
    hour_from_admission: "12", oxygen_device: "none", heart_rate: "72", respiratory_rate: "14", spo2_pct: "97",
    temperature_c: "36.9", systolic_bp: "122", diastolic_bp: "78", oxygen_flow: "0", mobility_score: "3",
    wbc_count: "7", lactate: "1.0", creatinine: "0.9", crp_level: "8", hemoglobin: "13.5",
  },
  deteriorating: {
    hour_from_admission: "30", oxygen_device: "hfnc", heart_rate: "122", respiratory_rate: "28", spo2_pct: "88",
    temperature_c: "38.7", systolic_bp: "92", diastolic_bp: "54", oxygen_flow: "30", mobility_score: "1",
    wbc_count: "17", lactate: "4.2", creatinine: "2.2", crp_level: "170", hemoglobin: "11",
  },
};

/** Convert string form state into an API payload (empty optional numbers are omitted). */
export function toPayload(form) {
  const out = {};
  for (const [k, v] of Object.entries(form)) {
    if (v === "" || v == null) continue;
    out[k] = k === "oxygen_device" ? v : Number(v);
  }
  return out;
}

export const fmt = (v, d = 1) => (v == null ? "—" : Number(v).toFixed(d).replace(/\.0+$/, ""));
export const pct = (score) => `${Math.round(score * 100)}`;
export const fmtTime = (iso) =>
  new Date(iso + (iso.endsWith("Z") ? "" : "Z")).toLocaleString([], {
    month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
  });
