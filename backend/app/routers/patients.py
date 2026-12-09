from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import schemas, services
from ..database import get_db
from ..deps import get_predictor
from ..ml.predictor import Predictor
from ..models import Observation, Patient, utcnow

router = APIRouter(prefix="/patients", tags=["patients"])
MAX_DEMO_PATIENTS = 200
MAX_OBSERVATIONS_PER_PATIENT = 100


def _get_or_404(db: Session, patient_id: int) -> Patient:
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(404, "Patient not found")
    return patient


@router.get("", response_model=list[schemas.PatientSummary])
def list_patients(
    level: schemas.RiskLevel | None = None,
    search: str | None = Query(None, max_length=60),
    db: Session = Depends(get_db),
):
    """Patients sorted by latest risk score (highest first)."""
    return services.patient_summaries(db, level, search)


@router.post("", response_model=schemas.PatientSummary, status_code=201)
def create_patient(body: schemas.PatientCreate, db: Session = Depends(get_db), p: Predictor = Depends(get_predictor)):
    count = db.scalar(select(func.count()).select_from(Patient)) or 0
    if count >= MAX_DEMO_PATIENTS:
        raise HTTPException(409, f"The shared demo is limited to {MAX_DEMO_PATIENTS} patients. Delete a demo record first.")

    patient = Patient(
        name=body.name, bed=body.bed, age=body.age, gender=body.gender,
        comorbidity_index=body.comorbidity_index, admission_type=body.admission_type,
        admitted_at=body.admitted_at or utcnow(),
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    if body.first_observation:
        services.add_observation(db, p, patient, body.first_observation)
    return next(s for s in services.patient_summaries(db) if s.id == patient.id)


@router.get("/{patient_id}", response_model=schemas.PatientDetail)
def get_patient(patient_id: int, db: Session = Depends(get_db), p: Predictor = Depends(get_predictor)):
    patient = _get_or_404(db, patient_id)
    return schemas.PatientDetail(
        **schemas.PatientOut.model_validate(patient).model_dump(),
        threshold=p.threshold,
        reliability=p.reliability,
        observations=[schemas.ObservationOut.model_validate(o) for o in patient.observations],
    )


@router.post("/{patient_id}/observations", response_model=schemas.ObservationOut, status_code=201)
def add_observation(patient_id: int, body: schemas.ObservationIn, db: Session = Depends(get_db), p: Predictor = Depends(get_predictor)):
    """Record new vitals/labs; the risk score is computed and stored automatically."""
    patient = _get_or_404(db, patient_id)
    count = db.scalar(select(func.count()).select_from(Observation).where(Observation.patient_id == patient_id)) or 0
    if count >= MAX_OBSERVATIONS_PER_PATIENT:
        raise HTTPException(409, f"A demo patient is limited to {MAX_OBSERVATIONS_PER_PATIENT} observations.")
    return services.add_observation(db, p, patient, body)


@router.delete("/{patient_id}", status_code=204)
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    db.delete(_get_or_404(db, patient_id))
    db.commit()
