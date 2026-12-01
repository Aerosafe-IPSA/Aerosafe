"""Tests des comptes de démonstration créés au démarrage de l'API."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees
from backend.comptes_demo import ComptesDemo
from backend.depot_utilisateurs import DepotUtilisateurs

SUPERVISEUR = {"email": "superviseur@aerosafe.fr", "mot_de_passe": "Superviseur-test"}
UTILISATEUR = {"email": "utilisateur@aerosafe.fr", "mot_de_passe": "Utilisateur-test"}


@pytest.fixture
def demo(monkeypatch):
    """Fichier .env d'une démonstration : les deux comptes sont demandés."""
    monkeypatch.setenv("COMPTES_DEMO", "oui")
    monkeypatch.setenv("DEMO_SUPERVISEUR_EMAIL", SUPERVISEUR["email"])
    monkeypatch.setenv("DEMO_SUPERVISEUR_MOT_DE_PASSE", SUPERVISEUR["mot_de_passe"])
    monkeypatch.setenv("DEMO_UTILISATEUR_EMAIL", UTILISATEUR["email"])
    monkeypatch.setenv("DEMO_UTILISATEUR_MOT_DE_PASSE", UTILISATEUR["mot_de_passe"])


def jeton(client, compte):
    """Se connecte et renvoie l'en-tête Authorization."""
    reponse = client.post("/login", json=compte)
    return {"Authorization": f"Bearer {reponse.json()['access_token']}"}


def test_les_deux_comptes_sont_crees_au_demarrage(demo):
    client = TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)

    assert (
        client.get("/me", headers=jeton(client, SUPERVISEUR)).json()["role"]
        == "superviseur"
    )
    assert (
        client.get("/me", headers=jeton(client, UTILISATEUR)).json()["role"]
        == "utilisateur"
    )
    assert client.get("/stats", headers=jeton(client, SUPERVISEUR)).status_code == 200
    assert client.get("/stats", headers=jeton(client, UTILISATEUR)).status_code == 403


def test_rien_n_est_cree_sans_la_variable(monkeypatch):
    monkeypatch.delenv("COMPTES_DEMO", raising=False)
    monkeypatch.setenv("DEMO_SUPERVISEUR_EMAIL", SUPERVISEUR["email"])
    monkeypatch.setenv("DEMO_SUPERVISEUR_MOT_DE_PASSE", SUPERVISEUR["mot_de_passe"])
    base = BaseDeDonnees("sqlite://")

    assert ComptesDemo(DepotUtilisateurs(base)).creer() == []
    assert DepotUtilisateurs(base).trouver(SUPERVISEUR["email"]) is None


def test_un_second_demarrage_ne_cree_rien_de_plus(demo):
    base = BaseDeDonnees("sqlite://")
    comptes = ComptesDemo(DepotUtilisateurs(base))

    assert comptes.creer() == [SUPERVISEUR["email"], UTILISATEUR["email"]]
    assert comptes.creer() == []


def test_un_compte_existant_garde_son_mot_de_passe(demo):
    base = BaseDeDonnees("sqlite://")
    depot = DepotUtilisateurs(base)
    depot.creer(SUPERVISEUR["email"], "mot-de-passe-choisi", "superviseur")

    ComptesDemo(depot).creer()

    compte = depot.trouver(SUPERVISEUR["email"])
    assert compte.verifier_mot_de_passe("mot-de-passe-choisi")
    assert not compte.verifier_mot_de_passe(SUPERVISEUR["mot_de_passe"])


def test_compte_ignore_si_son_mot_de_passe_manque(demo, monkeypatch):
    monkeypatch.delenv("DEMO_UTILISATEUR_MOT_DE_PASSE")
    base = BaseDeDonnees("sqlite://")

    assert ComptesDemo(DepotUtilisateurs(base)).creer() == [SUPERVISEUR["email"]]
