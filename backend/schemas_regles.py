"""Formats des réponses et requêtes de l'API pour les règles."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResumeRegle(BaseModel):
    """Configuration actuelle d'une règle."""

    nom_regle: str
    seuil: float
    gravite: str


class PatchSeuil(BaseModel):
    """Corps d'une requête PATCH pour modifier le seuil d'une règle."""

    seuil: float = Field(gt=0, description="Nouveau seuil (strictement positif)")
    gravite: str | None = Field(None, pattern="^(warning|critical)$")
