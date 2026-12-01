"""Formats des échanges de l'API pour les réglages des règles."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class RegleVue(BaseModel):
    """Une règle et ses réglages, tels que le superviseur les voit."""

    nom_regle: str
    description: str
    unite: str
    seuil: float
    gravite: str
    active: bool


class ModificationRegle(BaseModel):
    """Corps de la requête PATCH /rules/{nom_regle} ; un champ absent est conservé."""

    seuil: Optional[float] = Field(None, gt=0, description="Nouveau seuil")
    gravite: Optional[Literal["warning", "critical"]] = None
    active: Optional[bool] = None
