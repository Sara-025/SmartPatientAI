"""Generate shared, fictional demo patients and score them with the trained model.

No real hospital dataset is read by this endpoint.
"""
from datetime import timedelta
import secrets

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import services
from ..database import get_db
from ..deps import get_predictor
from ..ml.predictor import Predictor
from ..models import Patient, utcnow

router = APIRouter(prefix="/demo", tags=["demo"])

MAX_DEMO_PATIENTS = 200
OBSERVATION_HOURS = (4, 8, 12, 16)


def _synthetic_observation(rng: np.random.Generator, severity: float, progress: float) -> dict:
    """Create plausible fictional measurements; never derived from a real patient."""
    stress = severity + progress
    oxygen_device = (
        "niv" if stress >= 1.75 else
        "hfnc" if stress >= 1.35 else
        "mask" if stress >= 0.95 else
        "nasal" if stress >= 0.60 else
        "none"
    )
    oxygen_flow = None if oxygen_device == "none" else round(float(rng.uniform(2, 15 if oxygen_device != "niv" else 35)), 1)

    return {
        "heart_rate": round(float(np.clip(rng.normal(72 + 19 * stress, 7), 40, 180)), 1),
        "respiratory_rate": round(float(np.clip(rng.normal(15 + 5.2 * stress, 2.5), 8, 45)), 1),
        "spo2_pct": round(float(np.clip(rng.normal(97 - 3.0 * stress, 1.5), 70, 100)), 1),
        "temperature_c": round(float(np.clip(rng.normal(36.8 + 0.42 * stress, 0.25), 35.24, 40.5)), 2),
        "systolic_bp": round(float(np.clip(rng.normal(122 - 11 * stress, 8), 70, 185)), 1),
        "diastolic_bp": round(float(np.clip(rng.normal(78 - 5.5 * stress, 6), 40, 110)), 1),
        "oxygen_device": oxygen_device,
        "oxygen_flow": oxygen_flow,
        "mobility_score": round(float(np.clip(rng.normal(3.4 - 0.75 * stress, 0.45), 0, 4)), 1),
        "wbc_count": round(float(np.clip(rng.normal(7.0 + 2.8 * stress, 1.8), 2, 30)), 1),
        "lactate": round(float(np.clip(rng.normal(1.0 + 0.85 * stress, 0.35), 0.5, 8)), 2),
        "creatinine": round(float(np.clip(rng.normal(0.9 + 0.28 * stress, 0.18), 0.4, 4.5)), 2),
        "crp_level": round(float(np.clip(rng.normal(12 + 25 * stress, 12), 0, 250)), 1),
        "hemoglobin": round(float(np.clip(rng.normal(13.2 - 0.25 * stress, 0.7), 7, 17)), 1),
    }


@router.post("/seed")
def seed(
    n: int = Query(25, ge=1, le=50),
    reset: bool = False,
    db: Session = Depends(get_db),
    p: Predictor = Depends(get_predictor),
):
    """Append fictional patients. Public demo reset is intentionally disabled."""
    if reset:
        raise HTTPException(403, "Reset is disabled for the shared public demo.")

    current_count = db.scalar(select(func.count()).select_from(Patient)) or 0
    if current_count + n > MAX_DEMO_PATIENTS:
        raise HTTPException(
            409,
            f"The public demo is limited to {MAX_DEMO_PATIENTS} patients. Delete demo records before adding more.",
        )

    rng = np.random.default_rng()
    batch = secrets.token_hex(3).upper()
    now = utcnow()
    created = 0

    for index in range(1, n + 1):
        severity = float(rng.choice([0.0, 0.55, 1.15, 1.7], p=[0.30, 0.30, 0.25, 0.15]))
        age = int(rng.integers(21, 90))
        gender = str(rng.choice(["F", "M"]))
        comorbidity = int(rng.integers(0, 7))
        admission_type = str(rng.choice(["ED", "Elective", "Transfer"], p=[0.60, 0.25, 0.15]))
        latest_hour = OBSERVATION_HOURS[-1]
        admitted_at = now - timedelta(hours=latest_hour)

        patient = Patient(
            name=f"Demo Patient {batch}-{index:02d}",
            bed=f"DEMO-{batch}-{index:02d}",
            age=age,
            gender=gender,
            comorbidity_index=comorbidity,
            admission_type=admission_type,
            admitted_at=admitted_at,
        )
        db.add(patient)
        db.flush()

        rows = []
        raw_observations = []
        for step, hour in enumerate(OBSERVATION_HOURS):
            progress = step / max(len(OBSERVATION_HOURS) - 1, 1)
            raw = _synthetic_observation(rng, severity, progress)
            raw_observations.append((hour, raw))
            rows.append(services.model_row(patient, raw, float(hour)))

        predictions = p.predict(rows)
        for (hour, raw), model_row, prediction in zip(raw_observations, rows, predictions):
            db.add(
                services.build_observation(
                    patient,
                    model_row,
                    float(hour),
                    prediction,
                    admitted_at + timedelta(hours=hour),
                )
            )
        created += 1

    db.commit()
    return {"patients_created": created, "total_patients": current_count + created, "data_type": "synthetic"}
