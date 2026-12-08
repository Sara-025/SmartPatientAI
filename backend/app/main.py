from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (register tables)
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
    description="Early-warning API predicting patient deterioration within the next 12 hours. "
    "Decision support only – not a medical device.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_list, allow_methods=["*"], allow_headers=["*"]
)

for r in (system.router, predict.router, patients.router, dashboard.router, demo.router):
    app.include_router(r, prefix="/api")
