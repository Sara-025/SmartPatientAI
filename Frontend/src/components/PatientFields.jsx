/** Demographic inputs (age, gender, comorbidity, admission type). */
export default function PatientFields({ form, onChange }) {
  return (
    <div className="grid-fields">
      <label className="field">
        <span>Age <em>y</em><b className="req"> *</b></span>
        <input type="number" required min="0" max="120" value={form.age} onChange={(e) => onChange("age", e.target.value)} />
      </label>
      <label className="field">
        <span>Gender<b className="req"> *</b></span>
        <select value={form.gender} onChange={(e) => onChange("gender", e.target.value)}>
          <option value="F">Female</option>
          <option value="M">Male</option>
        </select>
      </label>
      <label className="field">
        <span>Comorbidity index<b className="req"> *</b></span>
        <input type="number" required min="0" max="20" value={form.comorbidity_index} onChange={(e) => onChange("comorbidity_index", e.target.value)} />
      </label>
      <label className="field">
        <span>Admission type<b className="req"> *</b></span>
        <select value={form.admission_type} onChange={(e) => onChange("admission_type", e.target.value)}>
          <option value="ED">Emergency (ED)</option>
          <option value="Elective">Elective</option>
          <option value="Transfer">Transfer</option>
        </select>
      </label>
    </div>
  );
}
