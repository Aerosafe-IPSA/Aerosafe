"""Tests du dépôt d'alertes, sur une base SQLite en mémoire."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from backend.bdd import BaseDeDonnees
from backend.depot_alertes import DepotAlertes
from backend.rules.alerte import Alerte
from backend.rules.moteur import MoteurRegles
from collector.modeles import Aeronef, EtatVol
from collector.service import ServiceCollecte

MAINTENANT = datetime(2025, 6, 1, 12, 0, 0, tzinfo=timezone.utc)


def alerte(
    icao24="39bd24",
    nom_regle="R1",
    date_heure=MAINTENANT,
    valeur_observee=400.0,
    seuil=300.0,
    message="test",
    statut="en cours",
) -> Alerte:
    return Alerte(icao24, nom_regle, date_heure, valeur_observee, seuil, message, statut)


@pytest.fixture
def base():
    return BaseDeDonnees("sqlite://")


def test_enregistre_une_alerte(base):
    depot = DepotAlertes(base)

    insertions = depot.enregistrer([alerte()])

    assert insertions == 1
    alertes = depot.lister()
    assert len(alertes) == 1
    assert alertes[0].aeronef == "39bd24"
    assert alertes[0].nom_regle == "R1"


def test_pas_de_doublon_dans_la_fenetre(base):
    depot = DepotAlertes(base)
    depot.enregistrer([alerte()])

    # Même règle, même aéronef, 5 minutes plus tard → doublon
    deuxieme = alerte(date_heure=MAINTENANT + timedelta(minutes=5))
    insertions = depot.enregistrer([deuxieme])

    assert insertions == 0
    assert len(depot.lister()) == 1


def test_alerte_hors_fenetre_acceptee(base):
    depot = DepotAlertes(base)
    depot.enregistrer([alerte()])

    # 11 minutes plus tard → hors fenêtre, doit être insérée
    tardive = alerte(date_heure=MAINTENANT + timedelta(minutes=11))
    insertions = depot.enregistrer([tardive])

    assert insertions == 1
    assert len(depot.lister()) == 2


def test_regles_differentes_pas_de_dedup(base):
    depot = DepotAlertes(base)
    depot.enregistrer([alerte(nom_regle="R1")])

    insertions = depot.enregistrer([alerte(nom_regle="R2")])

    assert insertions == 1
    assert len(depot.lister()) == 2


def test_aeronefs_differents_pas_de_dedup(base):
    depot = DepotAlertes(base)
    depot.enregistrer([alerte(icao24="aaaaaa")])

    insertions = depot.enregistrer([alerte(icao24="bbbbbb")])

    assert insertions == 1
    assert len(depot.lister()) == 2


def test_lister_filtre_par_icao24(base):
    depot = DepotAlertes(base)
    depot.enregistrer([alerte(icao24="aaaaaa"), alerte(icao24="bbbbbb", nom_regle="R2")])

    alertes_a = depot.lister(icao24="aaaaaa")
    assert len(alertes_a) == 1
    assert alertes_a[0].aeronef == "aaaaaa"


def test_lister_limite(base):
    depot = DepotAlertes(base)
    # 3 alertes différentes (règles différentes → pas de dédup)
    regles = ["R1", "R2", "R3"]
    for regle in regles:
        depot.enregistrer([alerte(nom_regle=regle)])

    assert len(depot.lister(limite=2)) == 2


def test_existe_deja_vrai(base):
    depot = DepotAlertes(base)
    a = alerte()
    depot.enregistrer([a])

    assert depot.existe_deja(a) is True


def test_existe_deja_faux_sur_base_vide(base):
    depot = DepotAlertes(base)

    assert depot.existe_deja(alerte()) is False


def test_service_detecte_et_enregistre(base):
    """Le service appelle _detecter() et les alertes arrivent en base."""
    etat_raw = [
        "39bd24", "AFR1462 ", "France",
        1762680000,
        # last_contact très ancien → R1 se déclenche
        1762680000 - 400,
        1.44, 43.63, 9144.0, False, 228.0, 200.0, -0.3,
        None, 9200.0, "1000", False, 0,
    ]
    aeronef = Aeronef("39bd24", "AFR1462", "France")
    aeronef.ajouter_etat(EtatVol.depuis_opensky(etat_raw, 1762680000))

    collecteur = MagicMock()
    collecteur.recuperer_etats.return_value = [aeronef]

    depot_alertes = DepotAlertes(base)
    service = ServiceCollecte(
        collecteur,
        moteur=MoteurRegles(),
        depot_alertes=depot_alertes,
    )
    service.executer_cycle()

    alertes = depot_alertes.lister()
    noms = {a.nom_regle for a in alertes}
    assert "R1" in noms
