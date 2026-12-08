"""Shared persistence + prediction logic used by the routers and the seeder."""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import schemas
from .ml.predictor import Predictor
from .models import Observation, Patient, utcnow

PATIENT_FIELDS = ["age", "gender", "comorbidity_index", "admission_type"]
OBS_FIELDS = [
    "heart_rate", "respiratory_rate", "spo2_pct", "temperature_c", "systolic_bp",
    "diastolic_bp", "oxygen_device", "oxygen_flow", "mobility_score", "wbc_count",
    "lactate", "creatinine", "crp_level", "hemoglobin",
]


def model_row(patient: Patient, obs: dict, hour: float) -> dict:
    row = {f: getattr(patient, f) for f in PATIENT_FIELDS}
    row.update({f: obs.get(f) for f in OBS_FIELDS})
    row["hour_from_admission"] = hour
    return row


def hours_since_admission(patient: Patient, now: datetime | None = None) -> float:
    now = now or utcnow()
    return round(max((now - patient.admitted_at).total_seconds() / 3600, 0.0), 2)


def build_observation(patient: Patient, obs: dict, hour: float, pred: dict, recorded_at: datetime) -> Observation:
    return Observation(
        patient_id=patient.id,
        hour_from_admission=hour,
        recorded_at=recorded_at,
        score=pred["score"],
        risk_level=pred["risk_level"],
        flagged=pred["flagged"],
        contributions=pred["contributions"],
        **{f: obs.get(f) for f in OBS_FIELDS},
    )


def add_observation(db: Session, predictor: Predictor, patient: Patient, data: schemas.ObservationIn) -> Observation:
    obs = data.model_dump()
    hour = obs.pop("hour_from_admission", None)
    if hour is None:
        hour = hours_since_admission(patient)
    pred = predictor.predict([model_row(patient, obs, hour)])[0]
    recorded = patient.admitted_at + timedelta(hours=hour)
    record = build_observation(patient, obs, hour, pred, recorded)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def patient_summaries(db: Session, level: str | None = None, search: str | None = None) -> list[schemas.PatientSummary]:
    rn = func.row_number().over(
        partition_by=Observation.patient_id,
        order_by=(Observation.hour_from_admission.desc(), Observation.id.desc()),
    ).label("rn")
    cnt = func.count().over(partition_by=Observation.patient_id).label("n")
    sub = select(
        Observation.patient_id, Observation.hour_from_admission, Observation.recorded_at,
        Observation.score, Observation.risk_level, Observation.flagged, Observation.contributions,
        rn, cnt,
    ).subquery()
    recent: dict[int, list] = {}
    for r in db.execute(select(sub).where(sub.c.rn <= 2).order_by(sub.c.patient_id, sub.c.rn)):
        recent.setdefault(r.patient_id, []).append(r)

    q = select(Patient)
    if search:
        like = f"%{search.strip()}%"
        q = q.where(Patient.name.ilike(like) | Patient.bed.ilike(like))
    out = []
    for p in db.scalars(q):
        rows = recent.get(p.id, [])
        latest = None
        if rows:
            r = rows[0]
            drivers = [c["label"] for c in r.contributions if c["direction"] == "increases"][:3]
            latest = schemas.LatestRisk(
                hour_from_admission=r.hour_from_admission, recorded_at=r.recorded_at, score=r.score,
                risk_level=r.risk_level, flagged=r.flagged,
                trend=round(r.score - rows[1].score, 4) if len(rows) > 1 else None,
                top_drivers=drivers,
            )
        summary = schemas.PatientSummary(
            **schemas.PatientOut.model_validate(p).model_dump(),
            n_observations=rows[0].n if rows else 0,
            latest=latest,
        )
        if level and (not latest or latest.risk_level != level):
            continue
        out.append(summary)
    out.sort(key=lambda s: (s.latest.score if s.latest else -1), reverse=True)
    return out
