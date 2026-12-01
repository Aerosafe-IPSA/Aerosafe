"""Routes de l'API pour l'analyse par intelligence artificielle (BF-11)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException

from backend.detection_ia import DonneesInsuffisantesError
from backend.schemas_ia import AnalyseIAVue
from backend.service_ia import ServiceIA


class ApiIA:
    """Expose l'analyse par IA sous l'adresse ``/ia``, pour le superviseur.

    Le contrôle d'accès est ajouté par ``ApplicationAeroSafe``.
    """

    def __init__(self, service: ServiceIA) -> None:
        """Déclare les routes.

        Args:
            service: le service qui lance les analyses et garde leur bilan.
        """
        self._service = service
        self._routeur = APIRouter(prefix="/ia", tags=["Intelligence artificielle"])
        self._routeur.add_api_route(
            "",
            self.derniere,
            methods=["GET"],
            response_model=Optional[AnalyseIAVue],
            summary="Bilan de la dernière analyse, ou rien si aucune n'a été lancée",
        )
        self._routeur.add_api_route(
            "/analyse",
            self.analyser,
            methods=["POST"],
            response_model=AnalyseIAVue,
            summary="Lancer une analyse : entraîner le modèle et enregistrer ses alertes",
        )

    @property
    def routeur(self) -> APIRouter:
        """Routeur FastAPI, à réserver au superviseur."""
        return self._routeur

    def derniere(self) -> Optional[AnalyseIAVue]:
        """Renvoie le bilan de la dernière analyse."""
        return self._service.derniere()

    def analyser(self) -> AnalyseIAVue:
        """Lance une analyse sur tout l'historique.

        Raises:
            HTTPException: 409 s'il n'y a pas assez d'observations en base.
        """
        try:
            return self._service.analyser()
        except DonneesInsuffisantesError as erreur:
            raise HTTPException(status_code=409, detail=str(erreur)) from erreur
