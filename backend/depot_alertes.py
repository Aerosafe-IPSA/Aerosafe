"""Enregistrement en base des alertes produites par le moteur de règles."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.bdd import AlerteTable, BaseDeDonnees
from backend.rules.alerte import Alerte

FENETRE_DEDUP = timedelta(minutes=10)


class DepotAlertes:
    """Enregistre et restitue les alertes dans la table ``alert``.

    Une alerte est considérée comme un doublon si la même règle a déjà
    déclenché une alerte pour le même aéronef dans les 10 dernières minutes
    (fenêtre de déduplication).
    """

    def __init__(self, base: BaseDeDonnees) -> None:
        self._moteur = base.moteur

    def existe_deja(self, alerte: Alerte) -> bool:
        """True si une alerte identique existe déjà dans la fenêtre de déduplication."""
        with Session(self._moteur) as session:
            fenetre = alerte.date_heure - FENETRE_DEDUP
            ligne = session.scalar(
                select(AlerteTable)
                .where(
                    AlerteTable.icao24 == alerte.aeronef,
                    AlerteTable.nom_regle == alerte.nom_regle,
                    AlerteTable.date_heure >= fenetre,
                )
                .limit(1)
            )
            return ligne is not None

    def enregistrer(self, alertes: list[Alerte]) -> int:
        """Insère les alertes nouvelles (sans doublon) et renvoie le nombre d'insertions."""
        insertions = 0
        with Session(self._moteur) as session:
            for alerte in alertes:
                fenetre = alerte.date_heure - FENETRE_DEDUP
                existe = session.scalar(
                    select(AlerteTable)
                    .where(
                        AlerteTable.icao24 == alerte.aeronef,
                        AlerteTable.nom_regle == alerte.nom_regle,
                        AlerteTable.date_heure >= fenetre,
                    )
                    .limit(1)
                )
                if existe is None:
                    session.add(
                        AlerteTable(
                            icao24=alerte.aeronef,
                            nom_regle=alerte.nom_regle,
                            date_heure=alerte.date_heure,
                            valeur_observee=alerte.valeur_observee,
                            seuil=alerte.seuil,
                            message=alerte.message,
                            statut=alerte.statut,
                            gravite=alerte.gravite,
                        )
                    )
                    insertions += 1
            session.commit()
        return insertions

    def lister(self, icao24: str | None = None, limite: int = 50) -> list[Alerte]:
        """Renvoie les dernières alertes, optionnellement filtrées par aéronef."""
        with Session(self._moteur) as session:
            q = (
                select(AlerteTable)
                .order_by(AlerteTable.date_heure.desc())
                .limit(limite)
            )
            if icao24 is not None:
                q = q.where(AlerteTable.icao24 == icao24)
            lignes = session.scalars(q).all()
            return [
                Alerte(
                    aeronef=ligne.icao24,
                    nom_regle=ligne.nom_regle,
                    date_heure=ligne.date_heure,
                    valeur_observee=ligne.valeur_observee,
                    seuil=ligne.seuil,
                    message=ligne.message,
                    statut=ligne.statut,
                    gravite=ligne.gravite,
                    id=ligne.id,
                )
                for ligne in lignes
            ]
