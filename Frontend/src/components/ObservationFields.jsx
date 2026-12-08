import { LAB_FIELDS, VITAL_FIELDS } from "../utils";

const DEVICES = ["none", "nasal", "mask", "hfnc", "niv"];

function NumField({ f, value, onChange }) {
  return (
    <label className="field">
      <span>
        {f.label} {f.unit && <em>{f.unit}</em>}
        {f.required && <b className="req"> *</b>}
      </span>
      <input
        type="number" inputMode="decimal" min={f.min} max={f.max} step={f.step}
        required={f.required} value={value ?? ""} onChange={(e) => onChange(f.key, e.target.value)}
        placeholder={f.required ? "" : "optional"}
      />
    </label>
  );
}

/** Controlled inputs for one observation. `form` holds strings; see utils.toPayload. */
export default function ObservationFields({ form, onChange, showHour = true }) {
  return (
    <>
      <div className="form-section">Vitals &amp; oxygen</div>
      <div className="grid-fields">
        {showHour && (
          <label className="field">
            <span>Hours since admission <em>h</em></span>
            <input
              type="number" min="0" max="720" step="0.5" value={form.hour_from_admission ?? ""}
              onChange={(e) => onChange("hour_from_admission", e.target.value)} placeholder="auto (now)"
            />
          </label>
        )}
        {VITAL_FIELDS.map((f) => (
          <NumField key={f.key} f={f} value={form[f.key]} onChange={onChange} />
        ))}
        <label className="field">
          <span>Oxygen device</span>
          <select value={form.oxygen_device} onChange={(e) => onChange("oxygen_device", e.target.value)}>
            {DEVICES.map((d) => (
              <option key={d} value={d}>{d === "hfnc" ? "HFNC" : d === "niv" ? "NIV" : d}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="form-section">Labs <span className="muted">(optional — missing values are imputed)</span></div>
      <div className="grid-fields">
        {LAB_FIELDS.map((f) => (
          <NumField key={f.key} f={f} value={form[f.key]} onChange={onChange} />
        ))}
      </div>
    </>
  );
}
