"""Comptes de démonstration, créés au démarrage de l'API.

Ils servent à essayer l'application sans passer par la ligne de commande.
Leurs adresses et leurs mots de passe ne sont pas dans le code : ils sont
lus dans le fichier ``.env`` (voir ``.env.example``).
"""

from __future__ import annotations

import logging
import os

from backend.depot_utilisateurs import CompteExistantError, DepotUtilisateurs
from backend.utilisateur import Utilisateur

logger = logging.getLogger("aerosafe")


class ComptesDemo:
    """Crée un compte superviseur et un compte utilisateur s'ils n'existent pas.

    Rien n'est créé tant que ``COMPTES_DEMO`` ne vaut pas ``oui`` : en dehors
    d'une démonstration, la variable reste absente ou vaut ``non``.
    """

    VARIABLES = (
        ("DEMO_SUPERVISEUR", Utilisateur.ROLE_SUPERVISEUR),
        ("DEMO_UTILISATEUR", Utilisateur.ROLE_UTILISATEUR),
    )

    def __init__(self, depot: DepotUtilisateurs) -> None:
        """Prépare la création.

        Args:
            depot: le dépôt où enregistrer les comptes.
        """
        self._depot = depot

    @staticmethod
    def actifs() -> bool:
        """Indique si le fichier .env demande les comptes de démonstration."""
        return os.getenv("COMPTES_DEMO", "non").strip().lower() in ("oui", "1", "true")

    def creer(self) -> list[str]:
        """Crée les comptes de démonstration qui manquent.

        Un compte déjà présent n'est pas modifié : son mot de passe reste le sien.
        Un compte dont l'adresse ou le mot de passe manque dans .env est ignoré.

        Returns:
            Les adresses des comptes créés pendant cet appel.
        """
        if not self.actifs():
            return []
        crees = []
        for prefixe, role in self.VARIABLES:
            email = os.getenv(f"{prefixe}_EMAIL", "").strip()
            mot_de_passe = os.getenv(f"{prefixe}_MOT_DE_PASSE", "")
            if not email or not mot_de_passe:
                continue
            try:
                compte = self._depot.creer(email, mot_de_passe, role)
            except CompteExistantError:
                continue
            crees.append(compte.email)
            logger.info("Compte de démonstration créé : %s (%s)", compte.email, role)
        return crees
