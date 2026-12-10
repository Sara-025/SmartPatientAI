# Build the React SPA, then serve it from the FastAPI application.
FROM node:22-alpine AS frontend-build
WORKDIR /frontend
COPY Frontend/package*.json ./
RUN npm ci
COPY Frontend/ ./
RUN npm run build

FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8000
WORKDIR /app
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY notebooks/smartpatient_app_bundle.joblib ./notebooks/smartpatient_app_bundle.joblib
COPY notebooks/smartpatient_final_metrics.json ./notebooks/smartpatient_final_metrics.json
COPY notebooks/smartpatient_confusion_matrix.csv ./notebooks/smartpatient_confusion_matrix.csv
COPY --from=frontend-build /frontend/dist ./backend/static/
ENV MODEL_BUNDLE_PATH=/app/notebooks/smartpatient_app_bundle.joblib \
    METRICS_PATH=/app/notebooks/smartpatient_final_metrics.json \
    CONFUSION_PATH=/app/notebooks/smartpatient_confusion_matrix.csv \
    DATABASE_URL=sqlite:////tmp/smartpatient-demo.db
EXPOSE 8000
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT}"]
