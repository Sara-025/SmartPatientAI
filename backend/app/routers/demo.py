"""Synthetic-only demo seeder. Never reads or samples the research dataset."""
from datetime import timedelta

import numpy as np
from fastapi import APIRouter, Depends, Query
from sqlalchemy import delete, func
from sqlalchemy.orm import Session

from .. import services
from ..database import get_db
from ..deps import get_predictor
from ..ml.predictor import Predictor
from ..models import Observation, Patient, utcnow

router = APIRouter(prefix="/demo", tags=["demo"])

OXYGEN = ("none", "nasal", "mask", "hfnc", "niv")


def _synthetic_patient(rng: np.random.Generator, index: int, now):
    """Create a fictional patient trajectory with plausible, bounded values."""
    elevated = index % 5 in (0, 1)
    age = int(rng.integers(45, 89) if elevated else rng.integers(18, 78))
    patient = Patient(
        name=f"Demo Patient {index:03d}",
        bed=f"D-{(index - 1) // 4 + 1}-{(index - 1) % 4 + 1:02d}",
        age=age,
        gender=str(rng.choice(["F", "M"])),
        comorbidity_index=int(rng.integers(2, 8) if elevated else rng.integers(0, 4)),
        admission_type=str(rng.choice(["ED", "Transfer", "Elective"], p=[0.55, 0.30, 0.15])),
        admitted_at=now - timedelta(hours=20),
    )
    return patient, elevated


def _trajectory(rng: np.random.Generator, elevated: bool):
    rows = []
    baseline_hr = float(rng.normal(88 if elevated else 76, 7))
    baseline_rr = float(rng.normal(21 if elevated else 16, 2))
    baseline_spo2 = float(rng.normal(94 if elevated else 97, 1.5))
    for step, hour in enumerate((0, 4, 8, 12, 16, 20)):
        progression = step / 5 if elevated else 0
        rows.append({
            "hour_from_admission": float(hour),
            "heart_rate": float(np.clip(baseline_hr + progression * 28 + rng.normal(0, 3), 45, 165)),
            "respiratory_rate": float(np.clip(baseline_rr + progression * 8 + rng.normal(0, 1.5), 9, 38)),
            "spo2_pct": float(np.clip(baseline_spo2 - progression * 7 + rng.normal(0, 0.8), 82, 100)),
            "temperature_c": float(np.clip(rng.normal(37.2 + progression * (1.1 if elevated else 0), 0.25), 35.8, 39.8)),
            "systolic_bp": float(np.clip(rng.normal(122 - progression * (24 if elevated else 0), 8), 82, 165)),
            "diastolic_bp": float(np.clip(rng.normal(76 - progression * (10 if elevated else 0), 6), 48, 100)),
            "oxygen_device": str(rng.choice(OXYGEN, p=[0.25, 0.35, 0.2, 0.12, 0.08] if elevated else [0.75, 0.18, 0.05, 0.015, 0.005])),
            "oxygen_flow": float(rng.uniform(1, 12)) if elevated and step >= 3 else None,
            "mobility_score": float(rng.integers(0, 3) if elevated else rng.integers(2, 5)),
            "wbc_count": float(np.clip(rng.normal(13 if elevated else 7.5, 2), 3, 24)),
            "lactate": float(np.clip(rng.normal(2.5 + progression * (1.5 if elevated else 0), 0.5), 0.5, 6)),
            "creatinine": float(np.clip(rng.normal(1.4 if elevated else 0.9, 0.25), 0.4, 3.5)),
            "crp_level": float(np.clip(rng.normal(85 if elevated else 18, 18), 1, 220)),
            "hemoglobin": float(np.clip(rng.normal(11.5 if elevated else 13.2, 1), 8, 17)),
        })
    return rows


@router.post("/seed")
def seed(
    n: int = Query(20, ge=1, le=100),
    reset: bool = False,
    db: Session = Depends(get_db),
    p: Predictor = Depends(get_predictor),
):
    """Add fictional records. Existing shared demo data is preserved by default."""
    current = db.scalar(select_count := func.count(Patient.id).select())
    if current and not reset:
        return {"patients_created": 0, "existing_patients": int(current), "message": "Shared demo data already exists."}

    if reset:
        db.execute(delete(Observation))
        db.execute(delete(Patient))
        db.commit()

    rng = np.random.default_rng(20261209)
    now = utcnow()
    created = 0
    for index in range(1, n + 1):
        patient, elevated = _synthetic_patient(rng, index, now)
        db.add(patient)
        db.flush()
        rows = _trajectory(rng, elevated)
        model_rows = [services.model_row(patient, row, row["hour_from_admission"]) for row in rows]
        predictions = p.predict(model_rows)
        for row, model_row, prediction in zip(rows, model_rows, predictions):
            obs = {field: model_row.get(field) for field in services.OBS_FIELDS}
            hour = row["hour_from_admission"]
            db.add(services.build_observation(
                patient, obs, hour, prediction, patient.admitted_at + timedelta(hours=hour)
            ))
        created += 1

    db.commit()
    return {"patients_created": created, "synthetic_only": True}
