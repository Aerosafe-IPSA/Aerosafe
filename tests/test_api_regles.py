"""Tests de l'API des règles (GET /rules, PATCH /rules/{nom_regle})."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees


@pytest.fixture
def client():
    base = BaseDeDonnees("sqlite://")
    return TestClient(ApplicationAeroSafe(base).app)


def test_lister_regles_renvoie_cinq_regles(client):
    regles = client.get("/rules").json()

    assert len(regles) == 5
    noms = {r["nom_regle"] for r in regles}
    assert noms == {"R1", "R2", "R3", "R4", "R5"}


def test_lister_regles_seuils_par_defaut(client):
    regles = {r["nom_regle"]: r for r in client.get("/rules").json()}

    assert regles["R1"]["seuil"] == 300.0
    assert regles["R2"]["seuil"] == 600.0
    assert regles["R3"]["seuil"] == 15.0
    assert regles["R4"]["seuil"] == 51.0
    assert regles["R5"]["seuil"] == 45.0


def test_lister_regles_gravite_par_defaut(client):
    regles = {r["nom_regle"]: r for r in client.get("/rules").json()}

    assert regles["R1"]["gravite"] == "critical"
    assert regles["R2"]["gravite"] == "warning"
    assert regles["R3"]["gravite"] == "critical"


def test_patch_seuil_modifie_la_valeur(client):
    reponse = client.patch("/rules/R1", json={"seuil": 120.0})

    assert reponse.status_code == 200
    assert reponse.json()["seuil"] == 120.0
    assert reponse.json()["nom_regle"] == "R1"


def test_patch_seuil_persiste(client):
    client.patch("/rules/R3", json={"seuil": 25.0})

    regles = {r["nom_regle"]: r for r in client.get("/rules").json()}
    assert regles["R3"]["seuil"] == 25.0


def test_patch_gravite_modifie_la_valeur(client):
    reponse = client.patch("/rules/R2", json={"seuil": 600.0, "gravite": "critical"})

    assert reponse.status_code == 200
    assert reponse.json()["gravite"] == "critical"


def test_patch_regle_inconnue_renvoie_404(client):
    reponse = client.patch("/rules/R9", json={"seuil": 10.0})

    assert reponse.status_code == 404


def test_patch_seuil_zero_renvoie_422(client):
    reponse = client.patch("/rules/R1", json={"seuil": 0.0})

    assert reponse.status_code == 422


def test_patch_gravite_invalide_renvoie_422(client):
    reponse = client.patch("/rules/R1", json={"seuil": 300.0, "gravite": "unknown"})

    assert reponse.status_code == 422
