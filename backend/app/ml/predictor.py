"""Loads the trained bundle and turns raw observations into risk scores
plus exact, per-patient explanations.

The production model is a linear SVM, so every score decomposes exactly:

    decision = intercept + sum_i coef_i * x_i      (x = preprocessed features)

Numeric features are centred by the StandardScaler, so ``coef * x`` is how much
a feature pushes this patient away from an "average" patient. One-hot columns
are grouped back into their original feature and measured relative to the mean
coefficient of that feature's categories. ``baseline + sum(contributions)``
equals the model's decision score (verified in tests).
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy.special import expit

from .model_utils import LinearSVMProbability

FEATURE_LABELS: dict[str, tuple[str, str]] = {
    "hour_from_admission": ("Hours since admission", "h"),
    "heart_rate": ("Heart rate", "bpm"),
    "respiratory_rate": ("Respiratory rate", "/min"),
    "spo2_pct": ("SpO₂", "%"),
    "temperature_c": ("Temperature", "°C"),
    "systolic_bp": ("Systolic BP", "mmHg"),
    "diastolic_bp": ("Diastolic BP", "mmHg"),
    "oxygen_device": ("Oxygen device", ""),
    "oxygen_flow": ("Oxygen flow", "L/min"),
    "mobility_score": ("Mobility score", ""),
    "wbc_count": ("WBC count", "×10⁹/L"),
    "lactate": ("Lactate", "mmol/L"),
    "creatinine": ("Creatinine", "mg/dL"),
    "crp_level": ("CRP", "mg/L"),
    "hemoglobin": ("Hemoglobin", "g/dL"),
    "age": ("Age", "y"),
    "gender": ("Gender", ""),
    "comorbidity_index": ("Comorbidity index", ""),
    "admission_type": ("Admission type", ""),
}

# Ranges present in the training data. Inputs outside them are still scored but
# flagged, because a linear model extrapolates blindly.
TRAINING_RANGES: dict[str, tuple[float, float]] = {
    "hour_from_admission": (0, 71),
    "heart_rate": (40, 180),
    "respiratory_rate": (8, 45),
    "spo2_pct": (70, 100),
    "temperature_c": (35.24, 40.5),
    "systolic_bp": (70, 184.56),
    "diastolic_bp": (40, 110),
    "oxygen_flow": (0, 56.19),
    "mobility_score": (0, 4),
    "wbc_count": (2, 30),
    "lactate": (0.5, 8),
    "creatinine": (0.4, 4.5),
    "crp_level": (0, 250),
    "hemoglobin": (7, 17),
    "age": (18, 90),
    "comorbidity_index": (0, 8),
}


def load_bundle(path: Path) -> dict[str, Any]:
    """Load the joblib bundle, making the notebook-defined class resolvable."""
    main = sys.modules["__main__"]
    if not hasattr(main, "LinearSVMProbability"):
        setattr(main, "LinearSVMProbability", LinearSVMProbability)
    return joblib.load(path)


def load_reliability(confusion_path: Path) -> dict[str, float] | None:
    """How often a Yes / No answer was right on the held-out test observations.

    Reads the 2x2 confusion matrix (rows = actual, columns = predicted, "No"
    first). Returns None if the file is missing or unusable.
    """
    try:
        with open(confusion_path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        tn, fp = (int(v) for v in rows[1][1:3])
        fn, tp = (int(v) for v in rows[2][1:3])
        return {
            "yes_correct": round(tp / (tp + fp), 4),  # precision
            "no_correct": round(tn / (tn + fn), 4),  # negative predictive value
            "detected": round(tp / (tp + fn), 4),  # recall
        }
    except (OSError, ValueError, IndexError, ZeroDivisionError):
        return None


class Predictor:
    def __init__(self, bundle_path: Path, moderate_cutoff: float, critical_cutoff: float,
                 confusion_path: Path | None = None):
        self.reliability = load_reliability(Path(confusion_path)) if confusion_path else None
        bundle = load_bundle(Path(bundle_path))
        self.model = bundle["model"]
        self.preprocessor = bundle["preprocessor"]
        self.model_name: str = bundle["model_name"]
        self.threshold: float = round(float(bundle["threshold"]), 4)
        self.horizon_hours: int = int(bundle["prediction_horizon_hours"])
        self.score_note: str = bundle["score_interpretation"]
        self.feature_columns: list[str] = list(bundle["feature_columns"])
        self.numeric: list[str] = list(bundle["numerical_features"])
        self.categorical: list[str] = list(bundle["categorical_features"])
        self.moderate_cutoff = moderate_cutoff
        self.critical_cutoff = critical_cutoff

        est = self.model.estimator_.model_  # fitted LinearSVC
        self._coef = est.coef_[0]
        self._intercept = float(est.intercept_[0])
        names = list(self.preprocessor.get_feature_names_out())
        self._num_idx = {f: names.index(f"num__{f}") for f in self.numeric}
        self._cat_idx = {
            f: [i for i, n in enumerate(names) if n.startswith(f"cat__{f}_")]
            for f in self.categorical
        }
        self.baseline = self._intercept + sum(
            float(np.mean(self._coef[idx])) for idx in self._cat_idx.values()
        )

    # ------------------------------------------------------------------ tiers
    def risk_level(self, score: float) -> str:
        if score >= self.critical_cutoff:
            return "critical"
        if score >= self.threshold:
            return "high"
        if score >= self.moderate_cutoff:
            return "moderate"
        return "low"

    # ---------------------------------------------------------------- predict
    def _frame(self, rows: list[dict[str, Any]]) -> pd.DataFrame:
        df = pd.DataFrame(rows).reindex(columns=self.feature_columns)
        for c in self.numeric:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
        for c in self.categorical:
            df[c] = df[c].astype(object).where(df[c].notna(), np.nan)
        return df

    def predict(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        df = self._frame(rows)
        X = self.preprocessor.transform(df)
        X = X.toarray() if hasattr(X, "toarray") else np.asarray(X)
        pos = list(self.model.classes_).index(1)
        scores = self.model.predict_proba(X)[:, pos]

        out = []
        for r, row in enumerate(rows):
            score = float(scores[r])
            out.append(
                {
                    "score": round(score, 4),
                    "threshold": self.threshold,
                    "flagged": bool(score >= self.threshold),
                    "will_deteriorate": bool(score >= self.threshold),
                    "reliability": self.reliability,
                    "risk_level": self.risk_level(score),
                    "horizon_hours": self.horizon_hours,
                    "contributions": self._contributions(X[r], row),
                    "warnings": self._warnings(row),
                }
            )
        return out

    # ----------------------------------------------------------- explanations
    def _contributions(self, x: np.ndarray, raw: dict[str, Any]) -> list[dict[str, Any]]:
        items = []
        for f in self.feature_columns:
            if f in self._num_idx:
                i = self._num_idx[f]
                c = float(x[i] * self._coef[i])
            else:
                idx = self._cat_idx[f]
                c = float(np.dot(x[idx], self._coef[idx]) - np.mean(self._coef[idx]))
            label, unit = FEATURE_LABELS.get(f, (f, ""))
            value = raw.get(f)
            if isinstance(value, float) and np.isnan(value):
                value = None
            items.append(
                {
                    "feature": f,
                    "label": label,
                    "unit": unit,
                    "value": value,
                    "contribution": round(c, 4),
                    "direction": "increases" if c > 0 else "decreases",
                }
            )
        items.sort(key=lambda d: abs(d["contribution"]), reverse=True)
        return items

    def _warnings(self, raw: dict[str, Any]) -> list[str]:
        msgs = []
        for f, (lo, hi) in TRAINING_RANGES.items():
            v = raw.get(f)
            if v is None or (isinstance(v, float) and np.isnan(v)):
                continue
            if v < lo or v > hi:
                msgs.append(
                    f"{FEATURE_LABELS[f][0]} = {v} is outside the range seen in training "
                    f"({lo}–{hi}); the score may be unreliable."
                )
        return msgs
