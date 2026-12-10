from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401
from .config import settings
from .database import Base, engine
from .ml.predictor import Predictor
from .routers import dashboard, demo, patients, predict, system


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    app.state.predictor = Predictor(
        settings.model_bundle_path, settings.moderate_cutoff, settings.critical_cutoff,
        settings.confusion_path,
    )
    yield


app = FastAPI(
    title="SmartPatient AI API",
    version="1.0.0",
    description="Synthetic public demo of a 12-hour clinical deterioration decision-support model. Not a medical device.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_list, allow_methods=["*"], allow_headers=["*"]
)

for r in (system.router, predict.router, patients.router, dashboard.router, demo.router):
    app.include_router(r, prefix="/api")

# In production the React build is served by this same FastAPI process.
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if (STATIC_DIR / "index.html").exists():
    if (STATIC_DIR / "assets").exists():
        app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        candidate = (STATIC_DIR / full_path).resolve()
        if candidate.is_file() and STATIC_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(STATIC_DIR / "index.html")
