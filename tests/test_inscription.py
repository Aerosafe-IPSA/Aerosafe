"""Tests de la création de compte : route POST /register et page d'inscription."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees

COMPTE = {"email": "nouveau@aerosafe.fr", "mot_de_passe": "motdepasse"}


@pytest.fixture
def client():
    """API branchée sur une base de test vide."""
    return TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)


def test_inscription_cree_un_compte_utilisateur(client):
    reponse = client.post("/register", json=COMPTE)

    assert reponse.status_code == 201
    assert reponse.json() == {"email": "nouveau@aerosafe.fr", "role": "utilisateur"}


def test_le_compte_cree_permet_de_se_connecter(client):
    client.post("/register", json=COMPTE)

    connexion = client.post("/login", json=COMPTE)

    assert connexion.status_code == 200
    jeton = {"Authorization": f"Bearer {connexion.json()['access_token']}"}
    assert client.get("/me", headers=jeton).json()["role"] == "utilisateur"
    assert client.get("/aircraft", headers=jeton).status_code == 200


def test_adresse_deja_utilisee(client):
    client.post("/register", json=COMPTE)

    reponse = client.post(
        "/register",
        json={"email": "NOUVEAU@aerosafe.fr", "mot_de_passe": "autremotdepasse"},
    )

    assert reponse.status_code == 409
    assert reponse.json()["detail"] == "Un compte existe déjà pour cette adresse"


def test_mot_de_passe_trop_court_ou_adresse_invalide(client):
    court = {"email": "nouveau@aerosafe.fr", "mot_de_passe": "court"}
    invalide = {"email": "pas-une-adresse", "mot_de_passe": "motdepasse"}

    assert client.post("/register", json=court).status_code == 422
    assert client.post("/register", json=invalide).status_code == 422


def test_l_inscription_ne_donne_jamais_le_role_superviseur(client):
    reponse = client.post("/register", json={**COMPTE, "role": "superviseur"})
    connexion = client.post("/login", json=COMPTE)
    jeton = {"Authorization": f"Bearer {connexion.json()['access_token']}"}

    assert reponse.json()["role"] == "utilisateur"
    assert client.get("/stats", headers=jeton).status_code == 403


def test_page_d_inscription_servie_et_branchee_sur_l_api(client):
    page = client.get("/app/inscription.html")

    assert page.status_code == 200
    assert '<script src="api.js?v=1.2.0"></script>' in page.text
    assert "api.inscrire(" in page.text
    assert 'href="login.html"' in page.text


def test_la_page_de_connexion_mene_a_l_inscription(client):
    assert 'href="inscription.html"' in client.get("/app/login.html").text


def test_feuille_de_style_commune_servie(client):
    reponse = client.get("/app/connexion.css")

    assert reponse.status_code == 200
    assert "text/css" in reponse.headers["content-type"]
