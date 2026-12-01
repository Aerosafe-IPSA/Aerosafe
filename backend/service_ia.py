"""Analyse par intelligence artificielle lancée depuis l'application."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import insert, select

from backend.bdd import AnalyseIaTable, BaseDeDonnees
from backend.depot_alertes import DepotAlertes
from backend.detection_ia import AnalyseIA, ComparaisonReglesIA
from backend.schemas_ia import AnalyseIAVue


class ServiceIA:
    """Lance une analyse, enregistre ses alertes et garde son bilan.

    L'analyse entraîne le modèle sur tout l'historique : elle prend quelques
    secondes et n'est donc pas refaite à chaque affichage. Le tableau de bord
    relit le bilan de la dernière analyse.
    """

    def __init__(self, base: BaseDeDonnees, depot_alertes: DepotAlertes) -> None:
        """Prépare le service.

        Args:
            base: connexion à la base AeroSafe.
            depot_alertes: où enregistrer les alertes produites par le modèle.
        """
        self._base = base
        self._moteur = base.moteur
        self._depot_alertes = depot_alertes

    @staticmethod
    def _vue(
        date_heure: datetime, bilan: ComparaisonReglesIA, alertes: int
    ) -> AnalyseIAVue:
        """Assemble le bilan d'une analyse pour l'API."""
        return AnalyseIAVue(
            date_heure=date_heure,
            observations=bilan.total,
            regles_et_ia=bilan.regles_et_ia,
            regles_seules=bilan.regles_seules,
            ia_seule=bilan.ia_seule,
            aucune=bilan.aucune,
            taux_accord=round(bilan.taux_accord, 4),
            part_des_regles_retrouvee=round(bilan.part_des_regles_retrouvee, 4),
            alertes_creees=alertes,
        )

    def analyser(self) -> AnalyseIAVue:
        """Entraîne le modèle, enregistre ses alertes et le bilan de l'analyse.

        Returns:
            Le bilan de l'analyse, avec le nombre d'alertes réellement ajoutées.

        Raises:
            DonneesInsuffisantesError: moins de 50 observations en base.
        """
        analyse = AnalyseIA(self._base)
        bilan = analyse.comparer()
        creees = self._depot_alertes.enregistrer(analyse.alertes())
        maintenant = datetime.now(timezone.utc)
        with self._moteur.begin() as connexion:
            connexion.execute(
                insert(AnalyseIaTable).values(
                    date_heure=maintenant,
                    observations=bilan.total,
                    regles_et_ia=bilan.regles_et_ia,
                    regles_seules=bilan.regles_seules,
                    ia_seule=bilan.ia_seule,
                    alertes_creees=creees,
                )
            )
        return self._vue(maintenant, bilan, creees)

    def derniere(self) -> AnalyseIAVue | None:
        """Renvoie le bilan de la dernière analyse, ou None si aucune n'a été lancée."""
        requete = select(AnalyseIaTable).order_by(AnalyseIaTable.id.desc()).limit(1)
        with self._moteur.connect() as connexion:
            ligne = connexion.execute(requete).first()
        if ligne is None:
            return None
        bilan = ComparaisonReglesIA(
            ligne.observations, ligne.regles_et_ia, ligne.regles_seules, ligne.ia_seule
        )
        return self._vue(ligne.date_heure, bilan, ligne.alertes_creees)
