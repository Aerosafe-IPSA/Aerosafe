"""Tests de l'analyse par IA lancée depuis l'application."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees
from backend.depot_utilisateurs import DepotUtilisateurs
from backend.detection_ia import AnalyseIA
from collector.depot_positions import DepotPositions
from collector.modeles import Aeronef, EtatVol

T0 = 1762680000


def aeronef(
    icao24,
    horodatage,
    vitesse=230.0,
    cap=200.0,
    taux=0.0,
    altitude=10000.0,
    au_sol=False,
):
    """Fabrique un aéronef avec un seul état, à l'instant donné."""
    etat = [
        icao24,
        "TEST",
        "France",
        horodatage - 2,
        horodatage - 1,
        1.44,
        43.63,
        altitude,
        au_sol,
        vitesse,
        cap,
        taux,
        None,
        altitude,
        "1000",
        False,
        0,
    ]
    avion = Aeronef(icao24, "TEST", "France")
    avion.ajouter_etat(EtatVol.depuis_opensky(etat, horodatage))
    return avion


def comptes(base):
    """Ajoute un compte utilisateur et un compte superviseur."""
    depot = DepotUtilisateurs(base)
    depot.creer("utilisateur@aerosafe.fr", "motdepasse")
    depot.creer("superviseur@aerosafe.fr", "superpass", "superviseur")


@pytest.fixture
def base():
    """Vingt vols ordinaires sur dix minutes, plus un vol en chute brutale."""
    base = BaseDeDonnees("sqlite://")
    depot = DepotPositions(base)
    for minute in range(10):
        instant = T0 + 60 * minute
        lot = [
            aeronef(
                f"aaa{i:03d}",
                instant,
                vitesse=220.0 + i,
                cap=(10.0 * i + minute) % 360,
                altitude=9000.0 + 100 * i,
            )
            for i in range(20)
        ]
        chute = minute == 9
        lot.append(
            aeronef(
                "bbb000",
                instant,
                vitesse=120.0 if chute else 230.0,
                cap=95.0 if chute else 200.0,
                taux=-40.0 if chute else 0.0,
                altitude=6000.0 if chute else 10000.0,
            )
        )
        depot.enregistrer(lot)
    comptes(base)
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
def superviseur(client):
    """En-tête d'un compte superviseur connecté."""
    return jeton(client, "superviseur@aerosafe.fr", "superpass")


def test_aucune_analyse_au_depart(client, superviseur):
    reponse = client.get("/ia", headers=superviseur)

    assert reponse.status_code == 200
    assert reponse.json() is None


def test_lancer_une_analyse(client, superviseur):
    bilan = client.post("/ia/analyse", headers=superviseur).json()

    assert bilan["observations"] == 210
    assert (
        bilan["regles_et_ia"]
        + bilan["regles_seules"]
        + bilan["ia_seule"]
        + bilan["aucune"]
        == 210
    )
    assert 0 <= bilan["taux_accord"] <= 1
    assert bilan["alertes_creees"] >= 1
    assert client.get("/ia", headers=superviseur).json()["observations"] == 210


def test_les_alertes_du_modele_s_affichent_comme_les_autres(client, superviseur):
    client.post("/ia/analyse", headers=superviseur)

    alertes = client.get("/alerts?regle=IA&limite=200", headers=superviseur).json()

    assert "bbb000" in {a["icao24"] for a in alertes}
    chute = next(a for a in alertes if a["icao24"] == "bbb000")
    assert chute["nom_regle"] == "IA"
    assert chute["valeur_observee"] > chute["seuil"]
    assert chute["message"].startswith("Vol atypique selon le modèle")
    assert client.get("/stats", headers=superviseur).json()["alertes_par_regle"][
        "IA"
    ] == len(alertes)
    assert len(client.get("/aircraft/bbb000/alerts", headers=superviseur).json()) >= 1


def test_une_seconde_analyse_ne_duplique_pas_les_alertes(client, superviseur):
    client.post("/ia/analyse", headers=superviseur)

    seconde = client.post("/ia/analyse", headers=superviseur).json()

    assert seconde["alertes_creees"] == 0


def test_pas_assez_de_donnees():
    base = BaseDeDonnees("sqlite://")
    DepotPositions(base).enregistrer([aeronef("aaa000", T0)])
    comptes(base)
    client = TestClient(ApplicationAeroSafe(base).app)

    reponse = client.post(
        "/ia/analyse", headers=jeton(client, "superviseur@aerosafe.fr", "superpass")
    )

    assert reponse.status_code == 409
    assert "50" in reponse.json()["detail"]


def test_analyse_reservee_au_superviseur(client):
    utilisateur = jeton(client, "utilisateur@aerosafe.fr", "motdepasse")

    assert client.get("/ia", headers=utilisateur).status_code == 403
    assert client.post("/ia/analyse", headers=utilisateur).status_code == 403
    assert client.post("/ia/analyse").status_code == 401


def test_le_modele_ne_signale_pas_les_aeronefs_au_sol():
    base = BaseDeDonnees("sqlite://")
    depot = DepotPositions(base)
    for minute in range(10):
        instant = T0 + 60 * minute
        lot = [
            aeronef(
                f"aaa{i:03d}", instant, vitesse=220.0 + i, altitude=9000.0 + 100 * i
            )
            for i in range(20)
        ]
        lot.append(aeronef("ccc000", instant, vitesse=0.0, altitude=0.0, au_sol=True))
        depot.enregistrer(lot)

    alertes = AnalyseIA(base).alertes()

    assert "ccc000" not in {a.aeronef for a in alertes}
