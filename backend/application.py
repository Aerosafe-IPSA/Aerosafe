"""Assemblage de l'application web AeroSafe."""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import RedirectResponse

from backend.api_aeronefs import ApiAeronefs
from backend.api_alertes import ApiAlertes
from backend.api_comptes import ApiComptes
from backend.api_connexion import ApiConnexion
from backend.api_ia import ApiIA
from backend.api_regles import ApiRegles
from backend.api_sante import ApiSante
from backend.bdd import BaseDeDonnees
from backend.comptes_demo import ComptesDemo
from backend.depot_aeronefs import DepotAeronefs
from backend.depot_alertes import DepotAlertes
from backend.depot_regles import DepotRegles
from backend.depot_utilisateurs import DepotUtilisateurs
from backend.pages_interface import PagesInterface
from backend.service_ia import ServiceIA

# Pages servies en local pendant le développement (python -m http.server, Live Server…)
ORIGINES_LOCALES = r"https?://(localhost|127\.0\.0\.1)(:\d+)?"


class ApplicationAeroSafe:
    """Crée l'application FastAPI et y branche les routes de chaque domaine.

    Toutes les routes, sauf ``/login``, ``/register`` et ``/health``, exigent un
    jeton valide (exigence BNF-03) ; ``/alerts``, ``/stats``, ``/rules``, ``/ia``
    et ``/users`` sont réservées au superviseur.
    Les pages de l'interface sont servies sous ``/app``.
    Pour ajouter un domaine (alertes, règles), il suffit de créer sa classe d'API
    et d'ajouter son routeur dans ``_brancher_routes``.
    """

    VERSION = "1.2.0"
    DOSSIER_INTERFACE = Path(__file__).resolve().parent.parent / "frontend"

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
        ComptesDemo(DepotUtilisateurs(self._base)).creer()
        self._brancher_routes()
        self._brancher_interface()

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
        depot_utilisateurs = DepotUtilisateurs(self._base)
        connexion = ApiConnexion(depot_utilisateurs)
        self._app.include_router(ApiSante(self._base, self.VERSION).routeur)
        compte_connecte = [Depends(connexion.garde.verifier)]
        self._app.include_router(connexion.routeur)
        self._app.include_router(
            ApiAeronefs(DepotAeronefs(self._base)).routeur, dependencies=compte_connecte
        )
        depot_alertes = DepotAlertes(self._base)
        alertes = ApiAlertes(depot_alertes)
        self._app.include_router(alertes.routeur_aeronef, dependencies=compte_connecte)
        superviseur = [Depends(connexion.garde_superviseur.verifier)]
        self._app.include_router(alertes.routeur, dependencies=superviseur)
        self._app.include_router(
            ApiRegles(DepotRegles(self._base)).routeur, dependencies=superviseur
        )
        self._app.include_router(
            ApiIA(ServiceIA(self._base, depot_alertes)).routeur, dependencies=superviseur
        )
        self._app.include_router(
            ApiComptes(depot_utilisateurs).routeur, dependencies=superviseur
        )

    def _brancher_interface(self) -> None:
        """Sert les pages du dossier ``frontend`` sous ``/app``.

        Les pages sont publiques ; ce sont les données, demandées à l'API par
        chaque page, qui exigent un jeton. La racine du site renvoie vers la page
        de connexion.
        """
        if self.DOSSIER_INTERFACE.is_dir():
            self._app.mount(
                "/app",
                PagesInterface(directory=self.DOSSIER_INTERFACE, html=True),
                name="interface",
            )
        self._app.add_api_route(
            "/", self.accueil, methods=["GET"], include_in_schema=False
        )

    def accueil(self) -> RedirectResponse:
        """Renvoie la racine du site vers la page de connexion."""
        return RedirectResponse("/app/login.html")

    @property
    def app(self) -> FastAPI:
        """Application FastAPI, à donner au serveur uvicorn."""
        return self._app
