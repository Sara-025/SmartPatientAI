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
