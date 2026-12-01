"""Formats des réponses de l'API pour les alertes et le tableau de bord."""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel


class AlerteVue(BaseModel):
    """Une alerte telle qu'elle est affichée dans l'interface."""

    id: int
    icao24: str
    callsign: Optional[str]
    nom_regle: str
    date_heure: datetime
    valeur_observee: float
    seuil: float
    message: str
    statut: str
    gravite: str


class ChangementStatut(BaseModel):
    """Corps de la requête PATCH /alerts/{id} : le nouveau statut de l'alerte."""

    statut: Literal["en cours", "traitée"]


class Statistiques(BaseModel):
    """Les chiffres affichés en haut du tableau de bord."""

    aeronefs_suivis: int
    alertes: int
    alertes_en_cours: int
    alertes_par_regle: dict[str, int]
