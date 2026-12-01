"""Tests de l'API des règles (GET /rules, PATCH /rules/{nom_regle})."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees
from backend.depot_utilisateurs import DepotUtilisateurs


@pytest.fixture
def base():
    b = BaseDeDonnees("sqlite://")
    depot = DepotUtilisateurs(b)
    depot.creer("superviseur@aerosafe.fr", "superpass", "superviseur")
    depot.creer("utilisateur@aerosafe.fr", "motdepasse")
    return b


@pytest.fixture
def client(base):
    return TestClient(ApplicationAeroSafe(base).app)


def superviseur(client):
    r = client.post("/login", json={"email": "superviseur@aerosafe.fr", "mot_de_passe": "superpass"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def utilisateur(client):
    r = client.post("/login", json={"email": "utilisateur@aerosafe.fr", "mot_de_passe": "motdepasse"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_lister_regles_renvoie_cinq_regles(client):
    regles = client.get("/rules", headers=superviseur(client)).json()
    assert len(regles) == 5
    assert {r["nom_regle"] for r in regles} == {"R1", "R2", "R3", "R4", "R5"}


def test_lister_regles_seuils_par_defaut(client):
    regles = {r["nom_regle"]: r for r in client.get("/rules", headers=superviseur(client)).json()}
    assert regles["R1"]["seuil"] == 300.0
    assert regles["R2"]["seuil"] == 600.0
    assert regles["R5"]["seuil"] == 45.0


def test_lister_regles_gravite_par_defaut(client):
    regles = {r["nom_regle"]: r for r in client.get("/rules", headers=superviseur(client)).json()}
    assert regles["R1"]["gravite"] == "critical"
    assert regles["R2"]["gravite"] == "warning"


def test_patch_seuil_modifie_la_valeur(client):
    h = superviseur(client)
    reponse = client.patch("/rules/R1", json={"seuil": 120.0}, headers=h)
    assert reponse.status_code == 200
    assert reponse.json()["seuil"] == 120.0


def test_patch_seuil_persiste(client):
    h = superviseur(client)
    client.patch("/rules/R3", json={"seuil": 25.0}, headers=h)
    regles = {r["nom_regle"]: r for r in client.get("/rules", headers=h).json()}
    assert regles["R3"]["seuil"] == 25.0


def test_patch_gravite_modifie_la_valeur(client):
    h = superviseur(client)
    reponse = client.patch("/rules/R2", json={"seuil": 600.0, "gravite": "critical"}, headers=h)
    assert reponse.status_code == 200
    assert reponse.json()["gravite"] == "critical"


def test_patch_regle_inconnue_renvoie_404(client):
    reponse = client.patch("/rules/R9", json={"seuil": 10.0}, headers=superviseur(client))
    assert reponse.status_code == 404


def test_patch_seuil_zero_renvoie_422(client):
    reponse = client.patch("/rules/R1", json={"seuil": 0.0}, headers=superviseur(client))
    assert reponse.status_code == 422


def test_regles_reserves_au_superviseur(client):
    h = utilisateur(client)
    assert client.get("/rules", headers=h).status_code == 403
    assert client.patch("/rules/R1", json={"seuil": 100.0}, headers=h).status_code == 403
    assert client.get("/rules").status_code == 401
