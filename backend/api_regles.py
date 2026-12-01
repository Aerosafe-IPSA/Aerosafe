"""Routes de l'API pour consulter et modifier les seuils des règles."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.depot_regles import DepotRegles
from backend.schemas_regles import PatchSeuil, ResumeRegle


class ApiRegles:
    """Expose les règles et leurs seuils sous l'adresse ``/rules``."""

    def __init__(self, depot: DepotRegles) -> None:
        self._depot = depot
        self._routeur = APIRouter(prefix="/rules", tags=["Règles"])
        self._routeur.add_api_route(
            "",
            self.lister,
            methods=["GET"],
            response_model=list[ResumeRegle],
            summary="Liste toutes les règles avec leur seuil actuel",
        )
        self._routeur.add_api_route(
            "/{nom_regle}",
            self.modifier,
            methods=["PATCH"],
            response_model=ResumeRegle,
            summary="Modifier le seuil (et optionnellement la gravité) d'une règle",
        )

    @property
    def routeur(self) -> APIRouter:
        return self._routeur

    def lister(self) -> list[ResumeRegle]:
        """Renvoie la configuration de toutes les règles."""
        return [ResumeRegle(nom_regle=c.nom_regle, seuil=c.seuil, gravite=c.gravite)
                for c in self._depot.lister()]

    def modifier(self, nom_regle: str, body: PatchSeuil) -> ResumeRegle:
        """Met à jour le seuil d'une règle, ou renvoie 404 si la règle est inconnue."""
        config = self._depot.mettre_a_jour(nom_regle.upper(), body.seuil, body.gravite)
        if config is None:
            raise HTTPException(status_code=404, detail="Règle inconnue")
        return ResumeRegle(nom_regle=config.nom_regle, seuil=config.seuil, gravite=config.gravite)
