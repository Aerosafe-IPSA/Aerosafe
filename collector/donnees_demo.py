"""Données de secours pour la démo, si OpenSky ne répond pas.

Usage :
    python -m collector.donnees_demo exporter   # base -> data/demo/positions.csv
    python -m collector.donnees_demo charger    # data/demo/positions.csv -> base
"""

from __future__ import annotations

import csv
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import select

from backend.bdd import AircraftTable, BaseDeDonnees, ObservationTable
from collector.depot_positions import DepotPositions
from collector.modeles import Aeronef, EtatVol


class DonneesDemo:
    """Copie l'historique des positions dans un fichier CSV, et le recharge.

    Le fichier sert de secours le jour de la démonstration : avec lui, la base
    se remplit de positions réelles sans attendre OpenSky.
    """

    FICHIER = Path("data/demo/positions.csv")

    def __init__(self, base: BaseDeDonnees, chemin: Path | None = None) -> None:
        """Prépare l'export ou le chargement.

        Args:
            base: base de données à lire ou à remplir.
            chemin: fichier CSV ; par défaut ``data/demo/positions.csv``.
        """
        self._base = base
        self._chemin = chemin or self.FICHIER

    @property
    def chemin(self) -> Path:
        """Fichier CSV lu ou écrit."""
        return self._chemin

    def exporter(self) -> int:
        """Copie toutes les positions de la base dans le fichier CSV.

        Returns:
            Le nombre de positions exportées.
        """
        requete = (
            select(
                ObservationTable.icao24,
                AircraftTable.callsign,
                AircraftTable.origin_country,
                ObservationTable.observed_at,
                ObservationTable.latitude,
                ObservationTable.longitude,
                ObservationTable.baro_altitude,
                ObservationTable.velocity,
                ObservationTable.true_track,
                ObservationTable.vertical_rate,
                ObservationTable.on_ground,
                ObservationTable.last_contact,
                ObservationTable.time_position,
            )
            .join(AircraftTable, AircraftTable.icao24 == ObservationTable.icao24)
            .order_by(ObservationTable.observed_at)
        )
        self._chemin.parent.mkdir(parents=True, exist_ok=True)
        nombre = 0
        with self._base.moteur.connect() as connexion:
            resultat = connexion.execute(requete)
            with self._chemin.open("w", newline="", encoding="utf-8") as fichier:
                ecrivain = csv.writer(fichier)
                ecrivain.writerow(resultat.keys())
                for ligne in resultat:
                    ecrivain.writerow(ligne)
                    nombre += 1
        return nombre

    @staticmethod
    def _nombre(texte: str) -> float | None:
        """Convertit une case du CSV en nombre, ou None si elle est vide."""
        return float(texte) if texte else None

    @staticmethod
    def _date(texte: str) -> datetime | None:
        """Convertit une case du CSV en date, ou None si elle est vide."""
        return datetime.fromisoformat(texte) if texte else None

    def _aeronef(self, ligne: dict) -> Aeronef:
        """Reconstruit un aéronef et son état à partir d'une ligne du CSV."""
        etat = EtatVol(
            horodatage=self._date(ligne["observed_at"]),
            latitude=self._nombre(ligne["latitude"]),
            longitude=self._nombre(ligne["longitude"]),
            altitude=self._nombre(ligne["baro_altitude"]),
            vitesse=self._nombre(ligne["velocity"]),
            cap=self._nombre(ligne["true_track"]),
            taux_vertical=self._nombre(ligne["vertical_rate"]),
            au_sol=ligne["on_ground"] == "True",
            last_contact=self._date(ligne["last_contact"]),
            time_position=self._date(ligne["time_position"]),
        )
        aeronef = Aeronef(
            ligne["icao24"], ligne["callsign"] or None, ligne["origin_country"] or None
        )
        aeronef.ajouter_etat(etat)
        return aeronef

    def charger(self) -> int:
        """Enregistre en base les positions du fichier CSV créé par ``exporter``.

        Les positions déjà présentes sont ignorées : on peut charger deux fois
        le même fichier sans créer de doublon.

        Returns:
            Le nombre de nouvelles positions enregistrées.
        """
        collectes: dict[datetime, list[Aeronef]] = {}
        with self._chemin.open(newline="", encoding="utf-8") as fichier:
            for ligne in csv.DictReader(fichier):
                aeronef = self._aeronef(ligne)
                horodatage = aeronef.derniere_position().horodatage
                collectes.setdefault(horodatage, []).append(aeronef)

        depot = DepotPositions(self._base)
        return sum(depot.enregistrer(aeronefs) for aeronefs in collectes.values())


def main() -> None:
    """Lance l'export ou le chargement selon le mot donné en ligne de commande."""
    load_dotenv()
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action not in ("exporter", "charger"):
        print("Usage : python -m collector.donnees_demo exporter|charger")
        sys.exit(1)
    donnees = DonneesDemo(BaseDeDonnees())
    if action == "exporter":
        print(f"{donnees.exporter()} positions exportées dans {donnees.chemin}")
    else:
        print(f"{donnees.charger()} positions chargées en base")


if __name__ == "__main__":
    main()
