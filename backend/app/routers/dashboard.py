from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas, services
from ..database import get_db
from ..deps import get_predictor
from ..ml.predictor import Predictor

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=schemas.DashboardOut)
def dashboard(db: Session = Depends(get_db), p: Predictor = Depends(get_predictor)):
    patients = services.patient_summaries(db)
    levels = {"low": 0, "moderate": 0, "high": 0, "critical": 0}
    scores = []
    for s in patients:
        if s.latest:
            levels[s.latest.risk_level] += 1
            scores.append(s.latest.score)
    return schemas.DashboardOut(
        total_patients=len(patients),
        flagged=levels["high"] + levels["critical"],
        by_level=levels,
        mean_score=round(sum(scores) / len(scores), 4) if scores else None,
        threshold=p.threshold,
    )
