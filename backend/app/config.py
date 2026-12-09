from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # backend/


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    model_bundle_path: Path = BASE_DIR.parent / "notebooks" / "smartpatient_app_bundle.joblib"
    metrics_path: Path = BASE_DIR.parent / "notebooks" / "smartpatient_final_metrics.json"
    confusion_path: Path = BASE_DIR.parent / "notebooks" / "smartpatient_confusion_matrix.csv"
    data_path: Path = BASE_DIR.parent / "data" / "hospital_deterioration_hourly_panel.csv"
    database_url: str = f"sqlite:///{BASE_DIR / 'smartpatient.db'}"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    moderate_cutoff: float = 0.30
    critical_cutoff: float = 0.75

    @property
    def sqlalchemy_database_url(self) -> str:
        # Render/Neon commonly provide postgres:// or postgresql:// URLs.
        # Use psycopg 3 explicitly with SQLAlchemy.
        if self.database_url.startswith("postgres://"):
            return self.database_url.replace("postgres://", "postgresql+psycopg://", 1)
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return self.database_url

    @property
    def cors_list(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
