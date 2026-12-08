import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import ErrorBox from "../components/ErrorBox";
import ObservationFields from "../components/ObservationFields";
import PatientFields from "../components/PatientFields";
import { EMPTY_OBS, PRESETS, toPayload } from "../utils";

export default function NewPatient() {
  const nav = useNavigate();
  const [patient, setPatient] = useState({
    name: "", bed: "", age: "", gender: "F", comorbidity_index: "0", admission_type: "ED",
  });
  const [withObs, setWithObs] = useState(true);
  const [obs, setObs] = useState({ ...EMPTY_OBS, hour_from_admission: "0" });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const setP = (k, v) => setPatient((s) => ({ ...s, [k]: v }));
  const setO = (k, v) => setObs((s) => ({ ...s, [k]: v }));

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      const payload = {
        name: patient.name.trim(),
        bed: patient.bed.trim() || null,
        age: Number(patient.age),
        gender: patient.gender,
        comorbidity_index: Number(patient.comorbidity_index || 0),
        admission_type: patient.admission_type,
      };
      if (withObs) payload.first_observation = toPayload(obs);
      const created = await api.createPatient(payload);
      nav(`/patients/${created.id}`);
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  }

  return (
    <div>
      <Link to="/" className="back">← Ward overview</Link>
      <div className="page-head"><h1>Admit a patient</h1></div>
      <form onSubmit={submit}>
        <div className="card">
          <h3>Patient</h3>
          <div className="grid-fields">
            <label className="field">
              <span>Name / identifier<b className="req"> *</b></span>
              <input required maxLength={120} value={patient.name} onChange={(e) => setP("name", e.target.value)} />
            </label>
            <label className="field">
              <span>Bed</span>
              <input maxLength={30} value={patient.bed} onChange={(e) => setP("bed", e.target.value)} />
            </label>
          </div>
          <PatientFields form={patient} onChange={setP} />
        </div>

        <div className="card">
          <div className="row between">
            <label className="check">
              <input type="checkbox" checked={withObs} onChange={(e) => setWithObs(e.target.checked)} />
              <b>Record first observation now</b>
            </label>
            {withObs && (
              <div className="row gap">
                <button type="button" className="btn small" onClick={() => setObs(PRESETS.stable)}>Fill: stable</button>
                <button type="button" className="btn small" onClick={() => setObs(PRESETS.deteriorating)}>Fill: deteriorating</button>
              </div>
            )}
          </div>
          {withObs && <ObservationFields form={obs} onChange={setO} />}
        </div>

        <ErrorBox message={error} />
        <button className="btn primary" disabled={saving}>{saving ? "Saving…" : "Admit patient"}</button>
      </form>
    </div>
  );
}
