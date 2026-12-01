"""Statistiques de vol d'un aéronef, calculées à partir de son trajet."""

from __future__ import annotations

from math import asin, cos, radians, sin, sqrt

from backend.schemas_aeronefs import PositionTrajet, StatistiquesVolVue


class StatistiquesVol:
    """Résume un trajet : distance, durée, altitude et vitesse.

    Les valeurs sont dans les unités d'OpenSky (mètres, m/s) ; la distance est
    en kilomètres. Altitude et vitesse ne tiennent compte que des positions en
    vol, pour qu'un roulage ne fausse pas les moyennes.
    """

    RAYON_TERRE_KM = 6371.0

    def __init__(self, positions: list[PositionTrajet]) -> None:
        """Prépare le calcul.

        Args:
            positions: le trajet, de la position la plus ancienne à la plus récente.
        """
        self._positions = positions

    @classmethod
    def distance_km(cls, depart: PositionTrajet, arrivee: PositionTrajet) -> float:
        """Distance à vol d'oiseau entre deux positions (formule de haversine)."""
        latitude_1, latitude_2 = radians(depart.latitude), radians(arrivee.latitude)
        ecart_latitude = latitude_2 - latitude_1
        ecart_longitude = radians(arrivee.longitude - depart.longitude)
        a = (
            sin(ecart_latitude / 2) ** 2
            + cos(latitude_1) * cos(latitude_2) * sin(ecart_longitude / 2) ** 2
        )
        return 2 * cls.RAYON_TERRE_KM * asin(sqrt(a))

    def distance_parcourue(self) -> float:
        """Somme des distances entre positions successives, en kilomètres."""
        situees = [
            position
            for position in self._positions
            if position.latitude is not None and position.longitude is not None
        ]
        return sum(
            self.distance_km(depart, arrivee)
            for depart, arrivee in zip(situees, situees[1:])
        )

    def duree_observation(self) -> float:
        """Temps écoulé entre la première et la dernière position, en secondes."""
        if len(self._positions) < 2:
            return 0.0
        ecart = self._positions[-1].horodatage - self._positions[0].horodatage
        return ecart.total_seconds()

    @staticmethod
    def _resume(valeurs: list[float]) -> tuple:
        """Renvoie (minimum, maximum, moyenne), ou trois None sans valeur."""
        if not valeurs:
            return None, None, None
        return min(valeurs), max(valeurs), round(sum(valeurs) / len(valeurs), 1)

    def calculer(self) -> StatistiquesVolVue:
        """Assemble les statistiques du trajet."""
        en_vol = [position for position in self._positions if not position.au_sol]
        altitudes = [p.altitude for p in en_vol if p.altitude is not None]
        vitesses = [p.vitesse for p in en_vol if p.vitesse is not None]
        altitude_min, altitude_max, altitude_moyenne = self._resume(altitudes)
        vitesse_min, vitesse_max, vitesse_moyenne = self._resume(vitesses)
        return StatistiquesVolVue(
            nombre_positions=len(self._positions),
            positions_en_vol=len(en_vol),
            duree_secondes=self.duree_observation(),
            distance_km=round(self.distance_parcourue(), 1),
            altitude_min=altitude_min,
            altitude_max=altitude_max,
            altitude_moyenne=altitude_moyenne,
            vitesse_min=vitesse_min,
            vitesse_max=vitesse_max,
            vitesse_moyenne=vitesse_moyenne,
        )
