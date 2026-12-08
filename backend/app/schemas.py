from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

OxygenDevice = Literal["none", "nasal", "mask", "hfnc", "niv"]
Gender = Literal["F", "M"]
AdmissionType = Literal["ED", "Elective", "Transfer"]
RiskLevel = Literal["low", "moderate", "high", "critical"]


class ObservationIn(BaseModel):
    """One set of vitals / labs. Labs and a few others are optional: missing
    values are median-imputed by the model's preprocessing pipeline."""

    hour_from_admission: float | None = Field(None, ge=0, le=720)
    heart_rate: float = Field(..., ge=20, le=250)
    respiratory_rate: float = Field(..., ge=4, le=60)
    spo2_pct: float = Field(..., ge=50, le=100)
    temperature_c: float = Field(..., ge=30, le=45)
    systolic_bp: float = Field(..., ge=40, le=260)
    diastolic_bp: float = Field(..., ge=20, le=150)
    oxygen_device: OxygenDevice = "none"
    oxygen_flow: float | None = Field(None, ge=0, le=80)
    mobility_score: float | None = Field(None, ge=0, le=4)
    wbc_count: float | None = Field(None, ge=0, le=100)
    lactate: float | None = Field(None, ge=0, le=30)
    creatinine: float | None = Field(None, ge=0, le=20)
    crp_level: float | None = Field(None, ge=0, le=500)
    hemoglobin: float | None = Field(None, ge=3, le=20)


class PatientBase(BaseModel):
    age: int = Field(..., ge=0, le=120)
    gender: Gender
    comorbidity_index: int = Field(0, ge=0, le=20)
    admission_type: AdmissionType


class PredictIn(ObservationIn, PatientBase):
    """Stand-alone prediction request (nothing is stored)."""

    hour_from_admission: float = Field(0, ge=0, le=720)


class Contribution(BaseModel):
    feature: str
    label: str
    unit: str
    value: float | str | None
    contribution: float
    direction: Literal["increases", "decreases"]


class Reliability(BaseModel):
    yes_correct: float
    no_correct: float
    detected: float


class PredictionOut(BaseModel):
    will_deteriorate: bool  # the Yes / No answer for the next `horizon_hours`
    reliability: Reliability | None = None
    score: float
    threshold: float
    flagged: bool
    risk_level: RiskLevel
    horizon_hours: int
    contributions: list[Contribution]
    warnings: list[str] = []


class BatchIn(BaseModel):
    items: list[PredictIn] = Field(..., min_length=1, max_length=500)


# ---------------------------------------------------------------- patients
class PatientCreate(PatientBase):
    name: str = Field(..., min_length=1, max_length=120)
    bed: str | None = Field(None, max_length=30)
    admitted_at: datetime | None = None
    first_observation: ObservationIn | None = None


class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    hour_from_admission: float
    recorded_at: datetime
    heart_rate: float
    respiratory_rate: float
    spo2_pct: float
    temperature_c: float
    systolic_bp: float
    diastolic_bp: float
    oxygen_device: str
    oxygen_flow: float | None
    mobility_score: float | None
    wbc_count: float | None
    lactate: float | None
    creatinine: float | None
    crp_level: float | None
    hemoglobin: float | None
    score: float
    risk_level: RiskLevel
    flagged: bool
    contributions: list[Contribution]


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    bed: str | None
    age: int
    gender: str
    comorbidity_index: int
    admission_type: str
    admitted_at: datetime


class LatestRisk(BaseModel):
    hour_from_admission: float
    recorded_at: datetime
    score: float
    risk_level: RiskLevel
    flagged: bool
    trend: float | None = None  # change vs previous observation
    top_drivers: list[str] = []


class PatientSummary(PatientOut):
    n_observations: int
    latest: LatestRisk | None


class PatientDetail(PatientOut):
    threshold: float
    reliability: Reliability | None = None
    observations: list[ObservationOut]


class DashboardOut(BaseModel):
    total_patients: int
    flagged: int
    by_level: dict[str, int]
    mean_score: float | None
    threshold: float
