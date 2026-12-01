"""Routes de l'API pour consulter et modifier les réglages des règles."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.depot_regles import ConfigRegle, DepotRegles
from backend.schemas_regles import ModificationRegle, RegleVue


class ApiRegles:
    """Expose les règles sous l'adresse ``/rules``, pour le superviseur (BF-09).

    Le contrôle d'accès est ajouté par ``ApplicationAeroSafe``.
    """

    def __init__(self, depot: DepotRegles) -> None:
        """Déclare les routes.

        Args:
            depot: le dépôt qui lit et modifie les réglages.
        """
        self._depot = depot
        self._routeur = APIRouter(prefix="/rules", tags=["Règles"])
        self._routeur.add_api_route(
            "",
            self.lister,
            methods=["GET"],
            response_model=list[RegleVue],
            summary="Les règles R1 à R5 et leurs réglages",
        )
        self._routeur.add_api_route(
            "/{nom_regle}",
            self.modifier,
            methods=["PATCH"],
            response_model=RegleVue,
            summary="Modifier le seuil ou la gravité d'une règle, l'activer ou la désactiver",
        )

    @property
    def routeur(self) -> APIRouter:
        """Routeur FastAPI, à réserver au superviseur."""
        return self._routeur

    @staticmethod
    def _vue(config: ConfigRegle) -> RegleVue:
        """Transforme les réglages lus en base en réponse de l'API."""
        return RegleVue(
            nom_regle=config.nom_regle,
            description=config.description,
            unite=config.unite,
            seuil=config.seuil,
            gravite=config.gravite,
            active=config.active,
        )

    def lister(self) -> list[RegleVue]:
        """Renvoie les réglages de toutes les règles."""
        return [self._vue(config) for config in self._depot.lister()]

    def modifier(self, nom_regle: str, donnees: ModificationRegle) -> RegleVue:
        """Modifie une règle ; le changement s'applique à la collecte suivante.

        Raises:
            HTTPException: 404 si la règle est inconnue.
        """
        config = self._depot.modifier(
            nom_regle, donnees.seuil, donnees.gravite, donnees.active
        )
        if config is None:
            raise HTTPException(status_code=404, detail="Règle inconnue")
        return self._vue(config)
