from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    bed: Mapped[str | None] = mapped_column(String(30), nullable=True)
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(String(1))
    comorbidity_index: Mapped[int] = mapped_column(Integer, default=0)
    admission_type: Mapped[str] = mapped_column(String(20))
    admitted_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    observations: Mapped[list["Observation"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan", order_by="Observation.hour_from_admission"
    )


class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True)
    hour_from_admission: Mapped[float] = mapped_column(Float)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    heart_rate: Mapped[float] = mapped_column(Float)
    respiratory_rate: Mapped[float] = mapped_column(Float)
    spo2_pct: Mapped[float] = mapped_column(Float)
    temperature_c: Mapped[float] = mapped_column(Float)
    systolic_bp: Mapped[float] = mapped_column(Float)
    diastolic_bp: Mapped[float] = mapped_column(Float)
    oxygen_device: Mapped[str] = mapped_column(String(10), default="none")
    oxygen_flow: Mapped[float | None] = mapped_column(Float, nullable=True)
    mobility_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    wbc_count: Mapped[float | None] = mapped_column(Float, nullable=True)
    lactate: Mapped[float | None] = mapped_column(Float, nullable=True)
    creatinine: Mapped[float | None] = mapped_column(Float, nullable=True)
    crp_level: Mapped[float | None] = mapped_column(Float, nullable=True)
    hemoglobin: Mapped[float | None] = mapped_column(Float, nullable=True)

    # prediction snapshot
    score: Mapped[float] = mapped_column(Float)
    risk_level: Mapped[str] = mapped_column(String(10), index=True)
    flagged: Mapped[bool] = mapped_column(Boolean)
    contributions: Mapped[list] = mapped_column(JSON, default=list)

    patient: Mapped[Patient] = relationship(back_populates="observations")
