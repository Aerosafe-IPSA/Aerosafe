"""Classe abstraite Regle — interface commune à toutes les règles."""

from __future__ import annotations

from abc import ABC, abstractmethod

from backend.rules.alerte import Alerte
from collector.modeles import Aeronef, EtatVol


class Regle(ABC):
    """Classe de base de toutes les règles du moteur.

    Une règle porte son seuil, son niveau de gravité et un interrupteur : le
    superviseur peut modifier le seuil et la gravité, ou désactiver la règle,
    sans redémarrer l'application. Les règles ne surveillent que les aéronefs
    en vol : au sol, le roulage et l'arrêt du transpondeur sont normaux.
    """

    GRAVITES = ("warning", "critical")

    def __init__(
        self,
        nom: str,
        seuil: float,
        gravite: str = "warning",
        description: str = "",
        unite: str = "",
    ) -> None:
        """Enregistre le nom court de la règle (ex. 'R3') et ses réglages.

        Args:
            nom: code de la règle, de R1 à R5.
            seuil: valeur au-delà de laquelle la règle se déclenche.
            gravite: « warning » ou « critical », reporté sur chaque alerte.
            description: ce que la règle détecte, en une phrase.
            unite: unité du seuil (s, m/s ou °).
        """
        self._nom = nom
        self._seuil = seuil
        self._gravite = gravite
        self._description = description
        self._unite = unite
        self._active = True

    @property
    def nom(self) -> str:
        """Code de la règle (R1 à R5)."""
        return self._nom

    @property
    def seuil(self) -> float:
        """Seuil en vigueur."""
        return self._seuil

    @property
    def gravite(self) -> str:
        """Niveau de gravité donné aux alertes de cette règle."""
        return self._gravite

    @property
    def description(self) -> str:
        """Ce que la règle détecte."""
        return self._description

    @property
    def unite(self) -> str:
        """Unité du seuil."""
        return self._unite

    @property
    def active(self) -> bool:
        """Indique si la règle est appliquée par le moteur."""
        return self._active

    def modifier_seuil(self, seuil: float) -> None:
        """Change le seuil de la règle.

        Raises:
            ValueError: le seuil n'est pas strictement positif.
        """
        if seuil <= 0:
            raise ValueError("Le seuil doit être strictement positif")
        self._seuil = seuil

    def modifier_gravite(self, gravite: str) -> None:
        """Change le niveau de gravité des alertes de la règle.

        Raises:
            ValueError: la gravité n'est ni « warning » ni « critical ».
        """
        if gravite not in self.GRAVITES:
            raise ValueError(f"Gravité inconnue : {gravite}")
        self._gravite = gravite

    def activer(self, active: bool) -> None:
        """Active ou désactive la règle."""
        self._active = active

    @abstractmethod
    def evaluer(self, aeronef: Aeronef) -> Alerte | None:
        """Renvoie une Alerte si la règle se déclenche, sinon None."""

    @staticmethod
    def _etat_en_vol(aeronef: Aeronef) -> EtatVol | None:
        """Renvoie le dernier état de l'aéronef, ou None s'il est au sol ou inconnu."""
        etat = aeronef.derniere_position()
        if etat is None or etat.au_sol:
            return None
        return etat

    def _alerte(
        self, aeronef: Aeronef, etat: EtatVol, valeur: float, message: str
    ) -> Alerte:
        """Fabrique l'alerte de cette règle pour l'état donné."""
        return Alerte(
            aeronef.icao24,
            self._nom,
            etat.horodatage,
            valeur,
            self._seuil,
            message,
            gravite=self._gravite,
        )
