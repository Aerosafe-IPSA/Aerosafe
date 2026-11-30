"""Service qui enchaîne collecte OpenSky et enregistrement en base, en continu."""

from __future__ import annotations

import logging
import time

from sqlalchemy.exc import SQLAlchemyError

from backend.depot_alertes import DepotAlertes
from backend.rules.moteur import MoteurRegles
from collector.collecteur import CollecteurOpenSky, ErreurOpenSky
from collector.depot_positions import DepotPositions
from collector.modeles import Aeronef

logger = logging.getLogger("collector")


class ServiceCollecte:
    """Interroge OpenSky à intervalle régulier, enregistre les positions et détecte les anomalies.

    Une erreur d'OpenSky ou de la base est journalisée sans arrêter le service :
    la collecte reprend au cycle suivant (exigence BNF-02 du cahier des charges).
    """

    def __init__(
        self,
        collecteur: CollecteurOpenSky,
        depot: DepotPositions | None = None,
        intervalle_secondes: int = 60,
        moteur: MoteurRegles | None = None,
        depot_alertes: DepotAlertes | None = None,
    ) -> None:
        """Prépare le service.

        Args:
            collecteur: le collecteur OpenSky à utiliser.
            depot: où enregistrer les positions ; None pour ne rien enregistrer.
            intervalle_secondes: délai entre le début de deux collectes.
            moteur: moteur de règles ; None pour désactiver la détection d'anomalies.
            depot_alertes: où enregistrer les alertes ; None pour désactiver.
        """
        self._collecteur = collecteur
        self._depot = depot
        self._intervalle = intervalle_secondes
        self._moteur_regles = moteur
        self._depot_alertes = depot_alertes

    @property
    def intervalle(self) -> int:
        """Délai entre deux collectes, en secondes."""
        return self._intervalle

    def _suivre(self, aeronefs: list[Aeronef]) -> int:
        """Enregistre les positions et renvoie le nombre de nouvelles observations."""
        if self._depot is None:
            return 0
        return self._depot.enregistrer(aeronefs)

    def _detecter(self, aeronefs: list[Aeronef]) -> int:
        """Applique le moteur de règles et enregistre les alertes nouvelles."""
        if self._moteur_regles is None or self._depot_alertes is None:
            return 0
        toutes_alertes = []
        for aeronef in aeronefs:
            toutes_alertes.extend(self._moteur_regles.analyser(aeronef))
        if not toutes_alertes:
            return 0
        return self._depot_alertes.enregistrer(toutes_alertes)

    def executer_cycle(self) -> int:
        """Fait une collecte, enregistre les positions et détecte les anomalies.

        Returns:
            Le nombre de nouvelles positions enregistrées (0 en cas d'erreur).
        """
        try:
            aeronefs = self._collecteur.recuperer_etats()
            logger.info("Collecte terminée : %d aéronefs", len(aeronefs))
            nouvelles = self._suivre(aeronefs)
            logger.info("%d nouvelles positions enregistrées en base", nouvelles)
            nb_alertes = self._detecter(aeronefs)
            if nb_alertes:
                logger.info("%d nouvelles alertes enregistrées", nb_alertes)
            return nouvelles
        except ErreurOpenSky as erreur:
            logger.warning("Collecte ignorée : %s", erreur)
        except SQLAlchemyError as erreur:
            logger.error("Enregistrement en base impossible : %s", erreur)
        return 0

    def lancer(self, cycles: int | None = None) -> None:
        """Enchaîne les cycles de collecte.

        Args:
            cycles: nombre de cycles à faire ; None pour tourner sans fin.
        """
        fait = 0
        while cycles is None or fait < cycles:
            debut = time.monotonic()
            self.executer_cycle()
            fait += 1
            if cycles is None or fait < cycles:
                time.sleep(max(0.0, self._intervalle - (time.monotonic() - debut)))
