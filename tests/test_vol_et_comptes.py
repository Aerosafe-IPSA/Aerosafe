"""Tests des statistiques de vol, de la gestion des comptes et de la route de suivi."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees
from backend.depot_utilisateurs import DepotUtilisateurs
from backend.statistiques_vol import StatistiquesVol
from collector.depot_positions import DepotPositions
from collector.modeles import Aeronef, EtatVol

T0 = 1762680000


def aeronef(icao24, horodatage, latitude, longitude, altitude, vitesse, au_sol=False):
    """Fabrique un aéronef avec un seul état, à l'instant et à la position donnés."""
    etat = [
        icao24,
        "AFR1462",
        "France",
        horodatage - 2,
        horodatage - 1,
        longitude,
        latitude,
        altitude,
        au_sol,
        vitesse,
        0.0,
        0.0,
        None,
        altitude,
        "1000",
        False,
        0,
    ]
    avion = Aeronef(icao24, "AFR1462", "France")
    avion.ajouter_etat(EtatVol.depuis_opensky(etat, horodatage))
    return avion


@pytest.fixture
def base():
    """Un aéronef qui roule puis vole plein nord, un degré de latitude en deux minutes."""
    base = BaseDeDonnees("sqlite://")
    depot = DepotPositions(base)
    depot.enregistrer([aeronef("39bd24", T0, 43.0, 1.0, None, 8.0, au_sol=True)])
    depot.enregistrer([aeronef("39bd24", T0 + 60, 43.5, 1.0, 9000.0, 200.0)])
    depot.enregistrer([aeronef("39bd24", T0 + 120, 44.0, 1.0, 11000.0, 240.0)])
    comptes = DepotUtilisateurs(base)
    comptes.creer("utilisateur@aerosafe.fr", "motdepasse")
    comptes.creer("superviseur@aerosafe.fr", "superpass", "superviseur")
    return base


@pytest.fixture
def client(base):
    """Client de test, sans connexion."""
    return TestClient(ApplicationAeroSafe(base).app)


def jeton(client, email, mot_de_passe):
    """Se connecte et renvoie l'en-tête Authorization."""
    reponse = client.post("/login", json={"email": email, "mot_de_passe": mot_de_passe})
    return {"Authorization": f"Bearer {reponse.json()['access_token']}"}


@pytest.fixture
def utilisateur(client):
    """En-tête d'un compte utilisateur connecté."""
    return jeton(client, "utilisateur@aerosafe.fr", "motdepasse")


@pytest.fixture
def superviseur(client):
    """En-tête d'un compte superviseur connecté."""
    return jeton(client, "superviseur@aerosafe.fr", "superpass")


def test_statistiques_de_vol(client, utilisateur):
    stats = client.get("/aircraft/39bd24/stats", headers=utilisateur).json()

    assert stats["nombre_positions"] == 3
    assert stats["positions_en_vol"] == 2
    assert stats["duree_secondes"] == 120
    # un degré de latitude vaut environ 111 km
    assert stats["distance_km"] == pytest.approx(111.2, abs=0.3)
    assert stats["altitude_min"] == 9000.0
    assert stats["altitude_max"] == 11000.0
    assert stats["altitude_moyenne"] == 10000.0
    # la vitesse de roulage ne compte pas
    assert stats["vitesse_min"] == 200.0
    assert stats["vitesse_moyenne"] == 220.0


def test_statistiques_sur_les_dernieres_minutes(client, utilisateur):
    stats = client.get("/aircraft/39bd24/stats?minutes=1", headers=utilisateur).json()

    assert stats["nombre_positions"] == 2
    assert stats["distance_km"] == pytest.approx(55.6, abs=0.2)


def test_statistiques_aeronef_inconnu(client, utilisateur):
    assert client.get("/aircraft/ffffff/stats", headers=utilisateur).status_code == 404


def test_statistiques_sans_position():
    stats = StatistiquesVol([]).calculer()

    assert stats.distance_km == 0
    assert stats.duree_secondes == 0
    assert stats.altitude_moyenne is None


def test_liste_des_comptes(client, superviseur):
    comptes = client.get("/users", headers=superviseur).json()

    assert comptes == [
        {"email": "superviseur@aerosafe.fr", "role": "superviseur"},
        {"email": "utilisateur@aerosafe.fr", "role": "utilisateur"},
    ]


def test_nommer_un_superviseur(client, superviseur):
    reponse = client.patch(
        "/users/utilisateur@aerosafe.fr",
        json={"role": "superviseur"},
        headers=superviseur,
    )

    assert reponse.status_code == 200
    assert reponse.json()["role"] == "superviseur"
    nouveau = jeton(client, "utilisateur@aerosafe.fr", "motdepasse")
    assert client.get("/alerts", headers=nouveau).status_code == 200


def test_un_superviseur_ne_change_pas_son_propre_role(client, superviseur):
    reponse = client.patch(
        "/users/superviseur@aerosafe.fr",
        json={"role": "utilisateur"},
        headers=superviseur,
    )

    assert reponse.status_code == 409


def test_changement_de_role_refuse(client, superviseur, utilisateur):
    inconnu = client.patch(
        "/users/personne@aerosafe.fr", json={"role": "superviseur"}, headers=superviseur
    )
    role_invente = client.patch(
        "/users/utilisateur@aerosafe.fr", json={"role": "admin"}, headers=superviseur
    )

    assert inconnu.status_code == 404
    assert role_invente.status_code == 422
    assert client.get("/users", headers=utilisateur).status_code == 403
    assert (
        client.patch(
            "/users/superviseur@aerosafe.fr",
            json={"role": "utilisateur"},
            headers=utilisateur,
        ).status_code
        == 403
    )


def test_route_de_suivi_sans_connexion(client):
    reponse = client.get("/health")

    assert reponse.status_code == 200
    assert reponse.json() == {
        "statut": "ok",
        "version": ApplicationAeroSafe.VERSION,
        "base": "ok",
    }
