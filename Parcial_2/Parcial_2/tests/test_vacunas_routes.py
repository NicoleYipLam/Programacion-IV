from __future__ import annotations

import pytest

from app import create_app
from app.services import world_bank_service


SAMPLE_RECORDS = [
    {
        "year": 2002,
        "country": "Panama",
        "country_code": "PAN",
        "indicator_id": "SH.IMM.MEAS",
        "indicator_name": "Immunization, measles (% of children ages 12-23 months)",
        "coverage_pct": 94.0,
        "unit": "percentage_of_children_12_23_months",
        "source": "World Bank",
    },
    {
        "year": 2001,
        "country": "Panama",
        "country_code": "PAN",
        "indicator_id": "SH.IMM.MEAS",
        "indicator_name": "Immunization, measles (% of children ages 12-23 months)",
        "coverage_pct": 92.0,
        "unit": "percentage_of_children_12_23_months",
        "source": "World Bank",
    },
]


@pytest.fixture
def client(monkeypatch):
    fake_fetch = lambda per_page=100: [dict(item) for item in SAMPLE_RECORDS]
    monkeypatch.setattr("app.services.world_bank_service.fetch_measles_records", fake_fetch)
    monkeypatch.setattr("app.routes.fetch_measles_records", fake_fetch)
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_vacunas_devuelve_todos_los_registros(client):
    response = client.get("/vacunas")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["count"] == 2
    assert len(payload["data"]) == 2
    assert payload["data"][0]["year"] == 2002


def test_get_vacunas_por_ano_existente(client):
    response = client.get("/vacunas/2001")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["data"]["year"] == 2001
    assert payload["data"]["coverage_pct"] == 92.0


def test_get_vacunas_por_ano_inexistente_retorna_404(client):
    response = client.get("/vacunas/1950")
    assert response.status_code == 404


def test_get_vacunas_por_provincia(client):
    response = client.get("/vacunas/provincia/Panama?year=2002")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["data"]["normalized_region"] == "panama"
    assert payload["data"]["year"] == 2002
    assert payload["data"]["is_simulated"] is True


def test_metodos_escritura_no_permitidos(client):
    assert client.post("/vacunas", json={}).status_code == 405
    assert client.put("/vacunas/2001", json={}).status_code == 405
    assert client.delete("/vacunas/2001").status_code == 405