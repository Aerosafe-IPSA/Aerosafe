"""Routes de l'API pour la gestion des comptes par le superviseur."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from backend.depot_utilisateurs import CompteInconnuError, DepotUtilisateurs
from backend.schemas import ChangementRole, UtilisateurInfo


class ApiComptes:
    """Expose les comptes sous l'adresse ``/users``, pour le superviseur.

    L'inscription ne crée que des comptes utilisateur : c'est ici qu'un
    superviseur en nomme un autre. Le contrôle d'accès est ajouté par
    ``ApplicationAeroSafe``.
    """

    def __init__(self, depot: DepotUtilisateurs) -> None:
        """Déclare les routes.

        Args:
            depot: le dépôt qui lit et modifie les comptes.
        """
        self._depot = depot
        self._routeur = APIRouter(prefix="/users", tags=["Comptes"])
        self._routeur.add_api_route(
            "",
            self.lister,
            methods=["GET"],
            response_model=list[UtilisateurInfo],
            summary="Liste des comptes et de leur rôle",
        )
        self._routeur.add_api_route(
            "/{email}",
            self.changer_role,
            methods=["PATCH"],
            response_model=UtilisateurInfo,
            summary="Changer le rôle d'un compte",
        )

    @property
    def routeur(self) -> APIRouter:
        """Routeur FastAPI, à réserver au superviseur."""
        return self._routeur

    def lister(self) -> list[UtilisateurInfo]:
        """Renvoie les comptes, sans aucune information sur les mots de passe."""
        return [
            UtilisateurInfo(email=compte.email, role=compte.role)
            for compte in self._depot.lister()
        ]

    def changer_role(
        self, email: str, donnees: ChangementRole, request: Request
    ) -> UtilisateurInfo:
        """Donne un autre rôle à un compte ; il s'applique à sa prochaine connexion.

        Raises:
            HTTPException: 409 si le superviseur modifie son propre compte (il
                resterait peut-être sans superviseur), 404 si le compte est inconnu.
        """
        if email.strip().lower() == request.state.utilisateur.email:
            raise HTTPException(
                status_code=409, detail="Tu ne peux pas changer ton propre rôle"
            )
        try:
            compte = self._depot.changer_role(email, donnees.role)
        except CompteInconnuError as erreur:
            raise HTTPException(status_code=404, detail="Compte inconnu") from erreur
        return UtilisateurInfo(email=compte.email, role=compte.role)
