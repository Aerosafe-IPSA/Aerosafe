"""
Schémas Pydantic pour la validation des données entrantes et sortantes de l'API.
Pydantic vérifie automatiquement les types et formats avant que le code s'exécute.
"""

from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Données attendues dans le body de la requête POST /login."""

    email: EmailStr  # Pydantic vérifie que c'est bien un email valide
    mot_de_passe: str


class InscriptionRequest(BaseModel):
    """Données attendues dans le body de la requête POST /register.

    Le rôle n'en fait pas partie : un compte créé par l'inscription est toujours
    un compte utilisateur.
    """

    email: EmailStr
    # bcrypt ne prend en compte que les 72 premiers octets d'un mot de passe
    mot_de_passe: str = Field(min_length=8, max_length=72)


class TokenResponse(BaseModel):
    """Réponse renvoyée après un login réussi."""

    access_token: str
    token_type: str = "bearer"  # Toujours "bearer" pour les JWT


class UtilisateurInfo(BaseModel):
    """Informations de l'utilisateur courant, extraites du token JWT."""

    email: str
    role: str


class ChangementRole(BaseModel):
    """Données attendues par PATCH /users/{email} : le nouveau rôle du compte."""

    role: Literal["utilisateur", "superviseur"]
