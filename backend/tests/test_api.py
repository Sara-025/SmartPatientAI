import os
import tempfile

import numpy as np
import pytest

# Use an isolated database for the test run (must be set before importing the app)
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

HEALTHY = dict(age=45, gender="M", comorbidity_index=1, admission_type="Elective", hour_from_admission=10,
               heart_rate=70, respiratory_rate=14, spo2_pct=97, temperature_c=36.9, systolic_bp=120,
               diastolic_bp=78, oxygen_device="none", oxygen_flow=0, mobility_score=3, wbc_count=7,
               lactate=1.0, creatinine=0.9, crp_level=8, hemoglobin=13.5)
SICK = dict(HEALTHY, age=78, comorbidity_index=0, admission_type="ED", heart_rate=125, respiratory_rate=30,
            spo2_pct=86, temperature_c=38.9, systolic_bp=88, diastolic_bp=50, oxygen_device="niv",
            oxygen_flow=30, mobility_score=0, wbc_count=18, lactate=4.5, creatinine=2.5, crp_level=180)


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_model(client):
    assert client.get("/api/health").json()["status"] == "ok"
    m = client.get("/api/model").json()
    assert m["horizon_hours"] == 12 and 0 < m["threshold"] < 1
    assert len(m["features"]) == 19


def test_sick_scores_higher_than_healthy(client):
    h = client.post("/api/predict", json=HEALTHY).json()
    s = client.post("/api/predict", json=SICK).json()
    assert 0 <= h["score"] <= 1 and 0 <= s["score"] <= 1
    assert s["score"] > h["score"]
    assert s["flagged"] and not h["flagged"]
    assert s["risk_level"] in ("high", "critical")


def test_yes_no_answer(client):
    h = client.post("/api/predict", json=HEALTHY).json()
    s = client.post("/api/predict", json=SICK).json()
    assert s["will_deteriorate"] is True and h["will_deteriorate"] is False
    r = s["reliability"]
    assert r["yes_correct"] == pytest.approx(3796 / (3796 + 8060), abs=1e-4)
    assert r["no_correct"] == pytest.approx(63225 / (63225 + 707), abs=1e-4)


def test_explanation_matches_model_decision(client):
    """baseline + sum(contributions) must equal the SVM decision score."""
    from scipy.special import expit

    p = app.state.predictor
    out = p.predict([SICK])[0]
    total = p.baseline + sum(c["contribution"] for c in out["contributions"])
    assert expit(total) == pytest.approx(out["score"], abs=1e-3)


def test_validation_and_range_warning(client):
    assert client.post("/api/predict", json=dict(HEALTHY, spo2_pct=150)).status_code == 422
    r = client.post("/api/predict", json=dict(HEALTHY, age=5)).json()
    assert any("outside the range" in w for w in r["warnings"])


def test_missing_optional_labs_are_imputed(client):
    body = {k: v for k, v in HEALTHY.items() if k not in ("lactate", "wbc_count", "crp_level")}
    r = client.post("/api/predict", json=body)
    assert r.status_code == 200 and np.isfinite(r.json()["score"])


def test_batch(client):
    r = client.post("/api/predict/batch", json={"items": [HEALTHY, SICK]}).json()
    assert len(r) == 2 and r[1]["score"] > r[0]["score"]


def test_patient_flow(client):
    pat = {"name": "Test Patient", "bed": "A1", "age": 70, "gender": "F", "comorbidity_index": 2,
           "admission_type": "ED"}
    created = client.post("/api/patients", json=pat).json()
    pid = created["id"]
    assert created["latest"] is None

    obs = {k: v for k, v in HEALTHY.items() if k not in ("age", "gender", "comorbidity_index", "admission_type")}
    sick = {k: v for k, v in SICK.items() if k not in ("age", "gender", "comorbidity_index", "admission_type")}
    assert client.post(f"/api/patients/{pid}/observations", json=dict(obs, hour_from_admission=1)).status_code == 201
    assert client.post(f"/api/patients/{pid}/observations", json=dict(sick, hour_from_admission=2)).status_code == 201

    detail = client.get(f"/api/patients/{pid}").json()
    assert [o["hour_from_admission"] for o in detail["observations"]] == [1, 2]
    lst = client.get("/api/patients").json()
    me = next(p for p in lst if p["id"] == pid)
    assert me["n_observations"] == 2 and me["latest"]["trend"] > 0
    dash = client.get("/api/dashboard").json()
    assert dash["total_patients"] >= 1

    assert client.get("/api/patients/99999").status_code == 404
    assert client.delete(f"/api/patients/{pid}").status_code == 204


def test_demo_seed_creates_synthetic_patients(client):
    response = client.post("/api/demo/seed?n=2")
    assert response.status_code == 200
    payload = response.json()
    assert payload["patients_created"] == 2
    assert payload["data_type"] == "synthetic"

    patients = client.get("/api/patients").json()
    demo_patients = [p for p in patients if p["name"].startswith("Demo Patient ")]
    assert len(demo_patients) >= 2

    detail = client.get(f"/api/patients/{demo_patients[0]['id']}").json()
    assert len(detail["observations"]) == 4
    assert all(o["hour_from_admission"] in (4, 8, 12, 16) for o in detail["observations"])


def test_public_demo_reset_is_disabled(client):
    response = client.post("/api/demo/seed?n=1&reset=true")
    assert response.status_code == 403
