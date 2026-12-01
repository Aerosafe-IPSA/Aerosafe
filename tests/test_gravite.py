"""Tests du champ gravite sur les alertes produites par chaque règle."""

from datetime import datetime, timedelta, timezone

from backend.rules.r1 import R1DelaiContact
from backend.rules.r2 import R2PositionAncienne
from backend.rules.r3 import R3VariationAltitude
from backend.rules.r4 import R4VariationVitesse
from backend.rules.r5 import R5ChangementCap
from collector.modeles import Aeronef, EtatVol

INSTANT = datetime(2026, 11, 24, 10, 0, tzinfo=timezone.utc)


def _aeronef_simple(icao24="39bd24", **valeurs):
    donnees = {
        "horodatage": INSTANT,
        "latitude": 44.0,
        "longitude": 0.2,
        "altitude": 9144.0,
        "vitesse": 228.0,
        "cap": 200.0,
        "taux_vertical": 0.0,
        "au_sol": False,
        "last_contact": INSTANT - timedelta(seconds=10),
        "time_position": INSTANT - timedelta(seconds=5),
    }
    donnees.update(valeurs)
    a = Aeronef(icao24, "TEST", "France")
    a.ajouter_etat(EtatVol(**donnees))
    return a


def test_r1_gravite_critical():
    aeronef = _aeronef_simple(last_contact=INSTANT - timedelta(seconds=400))
    alerte = R1DelaiContact().evaluer(aeronef)
    assert alerte is not None
    assert alerte.gravite == "critical"


def test_r2_gravite_warning():
    aeronef = _aeronef_simple(time_position=INSTANT - timedelta(seconds=700))
    alerte = R2PositionAncienne().evaluer(aeronef)
    assert alerte is not None
    assert alerte.gravite == "warning"


def test_r3_gravite_critical():
    aeronef = _aeronef_simple(taux_vertical=20.0)
    alerte = R3VariationAltitude().evaluer(aeronef)
    assert alerte is not None
    assert alerte.gravite == "critical"


def test_r4_gravite_critical():
    a = Aeronef("aaaaaa", "TEST", "France")
    a.ajouter_etat(EtatVol(INSTANT - timedelta(seconds=30), 44.0, 0.2, 9000.0, 100.0, 90.0, 0.0, False, INSTANT - timedelta(seconds=35), INSTANT - timedelta(seconds=35)))
    a.ajouter_etat(EtatVol(INSTANT, 44.1, 0.3, 9100.0, 200.0, 90.0, 0.0, False, INSTANT - timedelta(seconds=1), INSTANT - timedelta(seconds=1)))
    alerte = R4VariationVitesse().evaluer(a)
    assert alerte is not None
    assert alerte.gravite == "critical"


def test_r5_gravite_warning():
    a = Aeronef("bbbbbb", "TEST", "France")
    a.ajouter_etat(EtatVol(INSTANT - timedelta(seconds=30), 44.0, 0.2, 9000.0, 200.0, 10.0, 0.0, False, INSTANT - timedelta(seconds=35), INSTANT - timedelta(seconds=35)))
    a.ajouter_etat(EtatVol(INSTANT, 44.1, 0.3, 9100.0, 200.0, 70.0, 0.0, False, INSTANT - timedelta(seconds=1), INSTANT - timedelta(seconds=1)))
    alerte = R5ChangementCap().evaluer(a)
    assert alerte is not None
    assert alerte.gravite == "warning"


def test_gravite_personnalisable():
    regle = R1DelaiContact(seuil=300.0, gravite="warning")
    aeronef = _aeronef_simple(last_contact=INSTANT - timedelta(seconds=400))
    alerte = regle.evaluer(aeronef)
    assert alerte is not None
    assert alerte.gravite == "warning"
