"""Formats des réponses de l'API pour les alertes et le tableau de bord."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AlerteVue(BaseModel):
    """Une alerte telle qu'elle est affichée dans l'interface."""

    id: Optional[int] = None
    icao24: str
    callsign: Optional[str]
    nom_regle: str
    date_heure: datetime
    valeur_observee: float
    seuil: float
    message: str
    statut: str
    gravite: str


class PatchStatut(BaseModel):
    """Corps d'une requête PATCH pour changer le statut d'une alerte."""

    statut: str = Field(pattern="^(en cours|traite|ignore)$")


class Statistiques(BaseModel):
    """Les chiffres affichés en haut du tableau de bord."""

    aeronefs_suivis: int
    alertes: int
    alertes_par_regle: dict[str, int]
