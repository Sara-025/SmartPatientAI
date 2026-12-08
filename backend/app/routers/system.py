import csv
import json
from pathlib import Path

from fastapi import APIRouter, Depends

from ..config import settings
from ..deps import get_predictor
from ..ml.predictor import Predictor

router = APIRouter(tags=["system"])


@router.get("/health")
def health(p: Predictor = Depends(get_predictor)):
    return {"status": "ok", "model": p.model_name}


def _read_json(path: Path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data[0] if isinstance(data, list) else data
    except Exception:
        return None


def _read_confusion(path: Path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        return {"labels": rows[0][1:], "rows": [{"label": r[0], "values": [int(v) for v in r[1:]]} for r in rows[1:]]}
    except Exception:
        return None


@router.get("/model")
def model_info(p: Predictor = Depends(get_predictor)):
    return {
        "name": p.model_name,
        "target": "Clinical deterioration within the next 12 hours",
        "horizon_hours": p.horizon_hours,
        "threshold": p.threshold,
        "score_note": p.score_note,
        "features": [{"name": f} for f in p.feature_columns],
        "tiers": {
            "low": f"< {p.moderate_cutoff}",
            "moderate": f"{p.moderate_cutoff} – {p.threshold}",
            "high": f"{p.threshold} – {p.critical_cutoff}",
            "critical": f"≥ {p.critical_cutoff}",
        },
        "metrics": _read_json(settings.metrics_path),
        "confusion_matrix": _read_confusion(settings.confusion_path),
    }
