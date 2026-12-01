"""Tests de la supervision : réglages des règles, gravité, filtres et statut des alertes."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees
from backend.depot_alertes import DepotAlertes
from backend.depot_regles import DepotRegles
from backend.depot_utilisateurs import DepotUtilisateurs
from backend.rules.alerte import Alerte
from backend.rules.moteur import MoteurRegles
from backend.rules.r3 import R3VariationAltitude
from backend.rules.r5 import R5ChangementCap
from collector.depot_positions import DepotPositions
from collector.modeles import Aeronef, EtatVol
from collector.service import ServiceCollecte

T0 = datetime(2026, 12, 1, 14, 32, tzinfo=timezone.utc)


def aeronef(minute=0, cap=200.0, taux_vertical=-0.3, au_sol=False, icao24="39bd24"):
    """Fabrique un aéronef avec un seul état, reçu à T0 + minute."""
    instant = int(T0.timestamp()) + 60 * minute
    ligne = [
        icao24,
        "AFR1462",
        "France",
        instant - 2,
        instant - 1,
        1.44,
        43.63,
        9144.0,
        au_sol,
        228.0,
        cap,
        taux_vertical,
        None,
        9200.0,
        "1000",
        False,
        0,
    ]
    avion = Aeronef(icao24, "AFR1462", "France")
    avion.ajouter_etat(EtatVol.depuis_opensky(ligne, instant))
    return avion


def alerte(regle="R3", minutes=0, icao24="39bd24", gravite="critical"):
    """Fabrique une alerte comme le ferait le moteur de règles."""
    return Alerte(
        icao24,
        regle,
        T0 + timedelta(minutes=minutes),
        18.4,
        15.0,
        f"Alerte {regle}",
        gravite=gravite,
    )


class FauxCollecteur:
    """Collecteur de test : renvoie à chaque cycle le même aéronef, taux vertical imposé."""

    def __init__(self, taux):
        """Garde la liste des taux verticaux à renvoyer, un par cycle."""
        self._taux = list(taux)
        self._cycle = 0

    def recuperer_etats(self):
        """Renvoie l'aéronef du cycle courant."""
        avion = aeronef(self._cycle, taux_vertical=self._taux[self._cycle])
        self._cycle += 1
        return [avion]


@pytest.fixture
def base():
    """Base de test : deux aéronefs, trois alertes, deux comptes."""
    base = BaseDeDonnees("sqlite://")
    DepotPositions(base).enregistrer([aeronef(), aeronef(icao24="4ca7b3")])
    DepotAlertes(base).enregistrer(
        [
            alerte("R3", 0, gravite="critical"),
            alerte("R5", 1, gravite="warning"),
            alerte("R3", 2, icao24="4ca7b3", gravite="critical"),
        ]
    )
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
def superviseur(client):
    """En-tête d'un compte superviseur connecté."""
    return jeton(client, "superviseur@aerosafe.fr", "superpass")


@pytest.fixture
def utilisateur(client):
    """En-tête d'un compte utilisateur connecté."""
    return jeton(client, "utilisateur@aerosafe.fr", "motdepasse")


# ---------- Réglages des règles (BF-09)


def test_les_cinq_regles_et_leurs_seuils_de_depart(client, superviseur):
    regles = client.get("/rules", headers=superviseur).json()

    assert [r["nom_regle"] for r in regles] == ["R1", "R2", "R3", "R4", "R5"]
    assert [r["seuil"] for r in regles] == [300.0, 600.0, 15.0, 51.0, 45.0]
    assert all(r["active"] for r in regles)
    assert regles[2]["unite"] == "m/s"
    assert regles[2]["description"] == "Variation brutale d'altitude"


def test_modifier_un_seuil_une_gravite_et_desactiver_une_regle(client, superviseur):
    reponse = client.patch("/rules/r3", headers=superviseur, json={"seuil": 20})
    assert reponse.status_code == 200
    assert reponse.json()["seuil"] == 20.0
    assert reponse.json()["active"] is True

    client.patch(
        "/rules/R5", headers=superviseur, json={"active": False, "gravite": "critical"}
    )

    regles = {
        r["nom_regle"]: r for r in client.get("/rules", headers=superviseur).json()
    }
    assert regles["R3"]["seuil"] == 20.0
    assert regles["R5"]["active"] is False
    assert regles["R5"]["gravite"] == "critical"
    assert regles["R5"]["seuil"] == 45.0


def test_reglage_refuse(client, superviseur):
    assert (
        client.patch("/rules/R3", headers=superviseur, json={"seuil": 0}).status_code
        == 422
    )
    assert (
        client.patch(
            "/rules/R3", headers=superviseur, json={"gravite": "grave"}
        ).status_code
        == 422
    )
    assert (
        client.patch("/rules/R9", headers=superviseur, json={"seuil": 5}).status_code
        == 404
    )


def test_regles_reservees_au_superviseur(client, utilisateur):
    assert client.get("/rules", headers=utilisateur).status_code == 403
    assert (
        client.patch("/rules/R3", headers=utilisateur, json={"seuil": 99}).status_code
        == 403
    )
    assert client.get("/rules").status_code == 401


def test_un_seuil_modifie_s_applique_a_la_collecte_suivante():
    base = BaseDeDonnees("sqlite://")
    regles, alertes = DepotRegles(base), DepotAlertes(base)
    service = ServiceCollecte(
        FauxCollecteur([-18.0, -18.0]),
        DepotPositions(base),
        moteur=MoteurRegles(),
        depot_alertes=alertes,
        depot_regles=regles,
    )
    regles.modifier("R3", seuil=20.0)

    service.executer_cycle()
    assert alertes.lister() == []

    regles.modifier("R3", seuil=15.0)
    service.executer_cycle()
    relues = alertes.lister()
    assert [a.nom_regle for a in relues] == ["R3"]
    assert relues[0].seuil == 15.0


def test_une_regle_desactivee_ne_produit_plus_d_alerte():
    base = BaseDeDonnees("sqlite://")
    regles = DepotRegles(base)
    regles.modifier("R3", active=False)

    moteur = regles.moteur_configure()

    assert moteur.analyser(aeronef(taux_vertical=-18.0)) == []


def test_ajouter_une_regle_au_moteur():
    moteur = MoteurRegles([])
    moteur.ajouter_regle(R3VariationAltitude())

    assert [a.nom_regle for a in moteur.analyser(aeronef(taux_vertical=-18.0))] == [
        "R3"
    ]


def test_seuil_ou_gravite_invalide_sur_une_regle():
    regle = R3VariationAltitude()

    with pytest.raises(ValueError):
        regle.modifier_seuil(0)
    with pytest.raises(ValueError):
        regle.modifier_gravite("grave")


# ---------- Gravité (BF-10) et aéronefs au sol


def test_chaque_alerte_porte_la_gravite_de_sa_regle():
    assert (
        R3VariationAltitude().evaluer(aeronef(taux_vertical=-18.0)).gravite
        == "critical"
    )

    avion = aeronef(0, cap=10.0)
    avion.ajouter_etat(aeronef(1, cap=100.0).derniere_position())
    assert R5ChangementCap().evaluer(avion).gravite == "warning"


def test_un_aeronef_au_sol_ne_declenche_aucune_regle():
    avion = aeronef(0, cap=10.0, au_sol=True)
    avion.ajouter_etat(
        aeronef(1, cap=100.0, taux_vertical=-18.0, au_sol=True).derniere_position()
    )

    assert MoteurRegles().analyser(avion) == []


def test_le_decollage_n_est_pas_compare_au_roulage():
    avion = aeronef(0, cap=10.0, au_sol=True)
    avion.ajouter_etat(aeronef(1, cap=100.0).derniere_position())

    assert R5ChangementCap().evaluer(avion) is None


# ---------- Filtrer et traiter les alertes (BF-08)


def test_alertes_filtrees_par_regle_gravite_et_aeronef(client, superviseur):
    def codes(filtre):
        return [
            a["nom_regle"]
            for a in client.get(f"/alerts?{filtre}", headers=superviseur).json()
        ]

    assert codes("regle=r3") == ["R3", "R3"]
    assert codes("gravite=warning") == ["R5"]
    assert codes("regle=R3&icao24=4CA7B3") == ["R3"]
    assert codes("statut=traitée") == []


def test_marquer_une_alerte_comme_traitee(client, superviseur):
    premiere = client.get("/alerts?regle=R5", headers=superviseur).json()[0]
    assert premiere["statut"] == "en cours"
    assert premiere["gravite"] == "warning"

    reponse = client.patch(
        f"/alerts/{premiere['id']}", headers=superviseur, json={"statut": "traitée"}
    )

    assert reponse.status_code == 200
    assert reponse.json()["statut"] == "traitée"
    assert len(client.get("/alerts?statut=en cours", headers=superviseur).json()) == 2
    assert len(client.get("/alerts", headers=superviseur).json()) == 3
    stats = client.get("/stats", headers=superviseur).json()
    assert stats["alertes"] == 3
    assert stats["alertes_en_cours"] == 2


def test_statut_refuse_ou_alerte_inconnue(client, superviseur):
    assert (
        client.patch(
            "/alerts/1", headers=superviseur, json={"statut": "supprimée"}
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/alerts/9999", headers=superviseur, json={"statut": "traitée"}
        ).status_code
        == 404
    )


def test_traiter_une_alerte_reserve_au_superviseur(client, utilisateur):
    reponse = client.patch("/alerts/1", headers=utilisateur, json={"statut": "traitée"})

    assert reponse.status_code == 403


# ---------- Base créée avant la version 1.2


def test_une_ancienne_base_recoit_la_colonne_gravite(tmp_path):
    url = f"sqlite:///{tmp_path / 'ancienne.db'}"
    ancienne = create_engine(url)
    with ancienne.begin() as connexion:
        connexion.execute(
            text(
                "CREATE TABLE alert (id INTEGER PRIMARY KEY, icao24 VARCHAR(6), nom_regle VARCHAR(8), "
                "date_heure DATETIME, valeur_observee FLOAT, seuil FLOAT, message VARCHAR(200), "
                "statut VARCHAR(16))"
            )
        )
        connexion.execute(
            text(
                "INSERT INTO alert (icao24, nom_regle, date_heure, valeur_observee, seuil, message, statut) "
                "VALUES ('39bd24', 'R3', '2026-11-26 09:10:00', 18.4, 15.0, 'ancienne alerte', 'en cours')"
            )
        )
    ancienne.dispose()

    base = BaseDeDonnees(url)

    assert "gravite" in {c["name"] for c in inspect(base.moteur).get_columns("alert")}
    relues = DepotAlertes(base).lister()
    assert relues[0].message == "ancienne alerte"
    assert relues[0].gravite == "warning"
