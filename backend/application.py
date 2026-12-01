"""Assemblage de l'application web AeroSafe."""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api_aeronefs import ApiAeronefs
from backend.bdd import BaseDeDonnees
from backend.depot_aeronefs import DepotAeronefs

# Pages servies en local pendant le développement (python -m http.server, Live Server…)
ORIGINES_LOCALES = r"https?://(localhost|127\.0\.0\.1)(:\d+)?"


class ApplicationAeroSafe:
    """Crée l'application FastAPI et y branche les routes de chaque domaine.

    Pour ajouter un domaine (connexion, alertes, règles), il suffit de créer sa
    classe d'API et d'ajouter son routeur dans ``_brancher_routes``.
    """

    VERSION = "0.4.0"

    def __init__(self, base: BaseDeDonnees | None = None) -> None:
        """Prépare l'application.

        Args:
            base: connexion à la base ; par défaut celle décrite par le fichier .env.
        """
        self._base = base or BaseDeDonnees()
        self._app = FastAPI(
            title="AeroSafe",
            description="Surveillance et analyse des données aéronautiques OpenSky.",
            version=self.VERSION,
        )
        self._autoriser_frontend()
        self._brancher_routes()

    def _autoriser_frontend(self) -> None:
        """Autorise les pages du frontend à appeler l'API depuis le navigateur.

        Par défaut, toute page servie en local (localhost ou 127.0.0.1, quel que
        soit le port) est acceptée. En production, lister les adresses autorisées
        dans la variable ``AEROSAFE_ORIGINES``, séparées par des virgules.
        """
        origines = [
            origine.strip()
            for origine in os.getenv("AEROSAFE_ORIGINES", "").split(",")
            if origine.strip()
        ]
        self._app.add_middleware(
            CORSMiddleware,
            allow_origins=origines,
            allow_origin_regex=None if origines else ORIGINES_LOCALES,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type"],
        )

    def _brancher_routes(self) -> None:
        """Ajoute à l'application les routes de chaque domaine."""
        self._app.include_router(ApiAeronefs(DepotAeronefs(self._base)).routeur)

    @property
    def app(self) -> FastAPI:
        """Application FastAPI, à donner au serveur uvicorn."""
        return self._app
