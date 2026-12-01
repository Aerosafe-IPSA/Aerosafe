"""Format des réponses de l'API pour l'analyse par intelligence artificielle."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class AnalyseIAVue(BaseModel):
    """Le bilan d'une analyse : le modèle comparé aux règles R1 à R5."""

    date_heure: datetime
    observations: int
    regles_et_ia: int
    regles_seules: int
    ia_seule: int
    aucune: int
    taux_accord: float
    part_des_regles_retrouvee: float
    alertes_creees: int
