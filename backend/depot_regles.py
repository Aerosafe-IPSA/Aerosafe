"""Dépôt des configurations de seuils pour chaque règle."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.bdd import BaseDeDonnees, ConfigRegleTable

SEUILS_PAR_DEFAUT: dict[str, tuple[float, str]] = {
    "R1": (300.0, "critical"),
    "R2": (600.0, "warning"),
    "R3": (15.0, "critical"),
    "R4": (51.0, "critical"),
    "R5": (45.0, "warning"),
}


@dataclass
class ConfigRegle:
    """Seuil et gravité associés à une règle."""

    nom_regle: str
    seuil: float
    gravite: str


class DepotRegles:
    """Lit et met à jour les seuils des règles dans la base."""

    def __init__(self, base: BaseDeDonnees) -> None:
        self._moteur = base.moteur
        self._initialiser()

    def _initialiser(self) -> None:
        """Insère les seuils par défaut si la table est vide."""
        with Session(self._moteur) as session:
            if session.scalar(select(ConfigRegleTable).limit(1)) is None:
                for nom, (seuil, gravite) in SEUILS_PAR_DEFAUT.items():
                    session.add(ConfigRegleTable(nom_regle=nom, seuil=seuil, gravite=gravite))
                session.commit()

    def lister(self) -> list[ConfigRegle]:
        """Renvoie la configuration de toutes les règles."""
        with Session(self._moteur) as session:
            lignes = session.scalars(
                select(ConfigRegleTable).order_by(ConfigRegleTable.nom_regle)
            ).all()
            return [ConfigRegle(l.nom_regle, l.seuil, l.gravite) for l in lignes]

    def trouver(self, nom_regle: str) -> ConfigRegle | None:
        """Renvoie la configuration d'une règle, ou None si elle n'existe pas."""
        with Session(self._moteur) as session:
            ligne = session.get(ConfigRegleTable, nom_regle)
            if ligne is None:
                return None
            return ConfigRegle(ligne.nom_regle, ligne.seuil, ligne.gravite)

    def mettre_a_jour(self, nom_regle: str, seuil: float, gravite: str | None = None) -> ConfigRegle | None:
        """Met à jour le seuil (et optionnellement la gravité) d'une règle."""
        with Session(self._moteur) as session:
            ligne = session.get(ConfigRegleTable, nom_regle)
            if ligne is None:
                return None
            ligne.seuil = seuil
            if gravite is not None:
                ligne.gravite = gravite
            session.commit()
            return ConfigRegle(ligne.nom_regle, ligne.seuil, ligne.gravite)
