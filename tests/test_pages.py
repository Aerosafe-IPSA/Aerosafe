"""Tests des pages de l'interface : servies par l'API et branchées sur ClientApi."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees

PAGES = ["login.html", "recherche.html", "fiche-avion.html", "dashboard.html"]


@pytest.fixture(scope="module")
def client():
    """API branchée sur une base de test vide."""
    return TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)


@pytest.mark.parametrize("page", PAGES)
def test_page_servie_et_branchee_sur_le_client_de_l_api(client, page):
    reponse = client.get(f"/app/{page}")

    assert reponse.status_code == 200
    assert '<script src="api.js?v=1.1.0"></script>' in reponse.text
    assert "new ClientApi()" in reponse.text


@pytest.mark.parametrize("page", PAGES)
def test_aucun_mot_de_passe_ni_adresse_d_api_dans_la_page(client, page):
    contenu = client.get(f"/app/{page}").text

    assert "admin123" not in contenu
    assert "chercheur123" not in contenu
    assert "localhost:8000" not in contenu


def test_la_connexion_passe_par_le_serveur(client):
    contenu = client.get("/app/login.html").text

    assert "api.connecter(" in contenu


def test_les_pages_protegees_exigent_une_connexion(client):
    for page in ("recherche.html", "fiche-avion.html"):
        assert "api.exigerConnexion()" in client.get(f"/app/{page}").text
    assert (
        'api.exigerConnexion("superviseur")' in client.get("/app/dashboard.html").text
    )


def test_la_recherche_et_le_dashboard_menent_a_la_fiche(client):
    for page in ("recherche.html", "dashboard.html"):
        assert "fiche-avion.html?icao24=" in client.get(f"/app/{page}").text
