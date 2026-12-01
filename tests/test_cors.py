"""Tests de l'autorisation CORS qui permet au frontend d'appeler l'API."""

from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees


def preflight(client, origine):
    """Simule la requête de vérification envoyée par le navigateur avant un appel."""
    return client.options(
        "/aircraft",
        headers={
            "Origin": origine,
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization",
        },
    )


def test_page_locale_autorisee_par_defaut(monkeypatch):
    monkeypatch.delenv("AEROSAFE_ORIGINES", raising=False)
    client = TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)

    reponse = preflight(client, "http://localhost:8080")

    assert reponse.status_code == 200
    assert reponse.headers["access-control-allow-origin"] == "http://localhost:8080"


def test_site_externe_refuse_par_defaut(monkeypatch):
    monkeypatch.delenv("AEROSAFE_ORIGINES", raising=False)
    client = TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)

    reponse = preflight(client, "https://site-pirate.example")

    assert "access-control-allow-origin" not in reponse.headers


def test_origines_configurables(monkeypatch):
    monkeypatch.setenv(
        "AEROSAFE_ORIGINES", "https://aerosafe.example, https://autre.example"
    )
    client = TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)

    assert (
        preflight(client, "https://autre.example").headers[
            "access-control-allow-origin"
        ]
        == "https://autre.example"
    )
    assert (
        "access-control-allow-origin"
        not in preflight(client, "http://localhost:8080").headers
    )
