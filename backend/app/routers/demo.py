"""Demo helpers: populate the database with real patient trajectories sampled
from the project's hourly dataset, scored by the trained model."""
from datetime import timedelta

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete
from sqlalchemy.orm import Session

from .. import services
from ..config import settings
from ..database import get_db
from ..deps import get_predictor
from ..ml.predictor import Predictor
from ..models import Observation, Patient, utcnow

router = APIRouter(prefix="/demo", tags=["demo"])

COLUMNS = [
    "patient_id", "hour_from_admission", "heart_rate", "respiratory_rate", "spo2_pct", "temperature_c",
    "systolic_bp", "diastolic_bp", "oxygen_device", "oxygen_flow", "mobility_score", "wbc_count",
    "lactate", "creatinine", "crp_level", "hemoglobin", "age", "gender", "comorbidity_index",
    "admission_type", "deterioration_hour",
]


@router.post("/seed")
def seed(
    n: int = Query(25, ge=1, le=200),
    reset: bool = True,
    db: Session = Depends(get_db),
    p: Predictor = Depends(get_predictor),
):
    path = settings.data_path
    if not path.exists():
        raise HTTPException(404, f"Dataset not found at {path}. Set DATA_PATH in backend/.env")

    df = pd.read_csv(path, usecols=COLUMNS)
    rng = np.random.default_rng(int(utcnow().timestamp()) % 100000)
    per_patient = df.groupby("patient_id")["deterioration_hour"].first()
    det_ids = per_patient[per_patient >= 0].index.to_numpy()
    ok_ids = per_patient[per_patient < 0].index.to_numpy()
    n_det = min(int(round(n * 0.4)), len(det_ids))
    chosen = np.concatenate([
        rng.choice(det_ids, n_det, replace=False),
        rng.choice(ok_ids, min(n - n_det, len(ok_ids)), replace=False),
    ])
    rng.shuffle(chosen)

    if reset:
        db.execute(delete(Observation))
        db.execute(delete(Patient))
        db.commit()

    now = utcnow()
    created = 0
    for k, pid in enumerate(chosen, start=1):
        g = df[df.patient_id == pid].sort_values("hour_from_admission")
        det = int(g.deterioration_hour.iloc[0])
        # stop shortly before the event for deteriorating patients so the demo is interesting
        cutoff = max(det - int(rng.integers(1, 10)), 6) if det >= 0 else int(rng.integers(12, int(g.hour_from_admission.max()) + 1))
        g = g[(g.hour_from_admission <= cutoff) & ((det < 0) | (g.hour_from_admission < det))]
        if g.empty:
            continue
        first = g.iloc[0]
        patient = Patient(
            name=f"Patient {int(pid):05d}", bed=f"W{int(rng.integers(1, 5))}-{k:02d}",
            age=int(first.age), gender=first.gender, comorbidity_index=int(first.comorbidity_index),
            admission_type=first.admission_type,
            admitted_at=now - timedelta(hours=float(g.hour_from_admission.max())),
        )
        db.add(patient)
        db.flush()
        rows = []
        for _, r in g.iterrows():
            obs = {f: (None if pd.isna(r[f]) else r[f]) for f in services.OBS_FIELDS}
            rows.append(services.model_row(patient, obs, float(r.hour_from_admission)))
        preds = p.predict(rows)
        for (_, r), row, pred in zip(g.iterrows(), rows, preds):
            obs = {f: row[f] for f in services.OBS_FIELDS}
            hr = float(r.hour_from_admission)
            db.add(services.build_observation(patient, obs, hr, pred, patient.admitted_at + timedelta(hours=hr)))
        created += 1
    db.commit()
    return {"patients_created": created}
