"""Route de suivi : indique si l'application et sa base répondent."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.bdd import BaseDeDonnees


class ApiSante:
    """Expose ``/health``, sans connexion, pour Docker et pour le suivi."""

    def __init__(self, base: BaseDeDonnees, version: str) -> None:
        """Déclare la route.

        Args:
            base: connexion à la base AeroSafe.
            version: version de l'application, renvoyée dans la réponse.
        """
        self._moteur = base.moteur
        self._version = version
        self._routeur = APIRouter(tags=["Suivi"])
        self._routeur.add_api_route(
            "/health",
            self.etat,
            methods=["GET"],
            summary="État de l'application et de sa base",
        )

    @property
    def routeur(self) -> APIRouter:
        """Routeur FastAPI, public."""
        return self._routeur

    def base_joignable(self) -> bool:
        """Indique si la base répond à une requête simple."""
        try:
            with self._moteur.connect() as connexion:
                connexion.execute(text("SELECT 1"))
        except SQLAlchemyError:
            return False
        return True

    def etat(self) -> JSONResponse:
        """Renvoie 200 si tout répond, 503 si la base est injoignable."""
        joignable = self.base_joignable()
        contenu = {
            "statut": "ok" if joignable else "dégradé",
            "version": self._version,
            "base": "ok" if joignable else "injoignable",
        }
        return JSONResponse(contenu, status_code=200 if joignable else 503)
