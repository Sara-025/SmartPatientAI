from fastapi import APIRouter, Depends

from .. import schemas
from ..deps import get_predictor
from ..ml.predictor import Predictor

router = APIRouter(prefix="/predict", tags=["prediction"])


@router.post("", response_model=schemas.PredictionOut)
def predict_one(body: schemas.PredictIn, p: Predictor = Depends(get_predictor)):
    """Score a single observation without storing anything (what-if calculator)."""
    return p.predict([body.model_dump()])[0]


@router.post("/batch", response_model=list[schemas.PredictionOut])
def predict_batch(body: schemas.BatchIn, p: Predictor = Depends(get_predictor)):
    return p.predict([i.model_dump() for i in body.items])
