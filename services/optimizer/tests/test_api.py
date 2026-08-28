from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def payload():
    return {
        "month": 7,
        "budget": 1160,
        "resources": {"personnel": 8, "uavs": 3, "cameras": 12},
    }


def test_health_identifies_faithful_reproduction():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model": "paper-faithful-reproduction"}


def test_simulate_returns_end_to_end_paper_result_deterministically():
    first = client.post("/api/simulate", json=payload())
    second = client.post("/api/simulate", json=payload())

    assert first.status_code == 200
    assert first.json() == second.json()
    assert first.json()["mode"] == "paper_faithful"
    assert first.json()["grid"]["rows"] == 160
    assert first.json()["solver"]["identifiable_optimum"] is False


def test_simulate_rejects_invalid_month_and_negative_resource():
    invalid_month = payload()
    invalid_month["month"] = 13
    negative = payload()
    negative["resources"]["uavs"] = -1

    assert client.post("/api/simulate", json=invalid_month).status_code == 422
    assert client.post("/api/simulate", json=negative).status_code == 422


def test_simulate_rejects_negative_budget():
    invalid = payload()
    invalid["budget"] = -1

    assert client.post("/api/simulate", json=invalid).status_code == 422
