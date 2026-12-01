"""Réglages des règles, lus et modifiés dans la table ``rule``."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import insert, select, update

from backend.bdd import BaseDeDonnees, RegleTable
from backend.rules.base import Regle
from backend.rules.moteur import MoteurRegles


@dataclass
class ConfigRegle:
    """Les réglages d'une règle : seuil, gravité et activation."""

    nom_regle: str
    description: str
    unite: str
    seuil: float
    gravite: str
    active: bool


class DepotRegles:
    """Lit et met à jour les réglages des règles.

    À la création, chaque règle du moteur absente de la table y est ajoutée
    avec ses valeurs de départ (celles du cahier des charges).
    """

    def __init__(self, base: BaseDeDonnees) -> None:
        """Prépare le dépôt et complète la table avec les règles manquantes.

        Args:
            base: connexion à la base AeroSafe.
        """
        self._moteur = base.moteur
        self._modeles: dict[str, Regle] = {
            regle.nom: regle for regle in MoteurRegles.regles_par_defaut()
        }
        self._initialiser()

    def _initialiser(self) -> None:
        """Ajoute à la table les règles qui n'y sont pas encore."""
        with self._moteur.begin() as connexion:
            presentes = set(connexion.scalars(select(RegleTable.nom_regle)))
            for nom, regle in self._modeles.items():
                if nom in presentes:
                    continue
                connexion.execute(
                    insert(RegleTable).values(
                        nom_regle=nom,
                        seuil=regle.seuil,
                        gravite=regle.gravite,
                        active=True,
                    )
                )

    def _config(self, ligne) -> ConfigRegle:
        """Assemble les réglages lus en base et la description de la règle."""
        modele = self._modeles.get(ligne.nom_regle)
        return ConfigRegle(
            nom_regle=ligne.nom_regle,
            description=modele.description if modele else "",
            unite=modele.unite if modele else "",
            seuil=ligne.seuil,
            gravite=ligne.gravite,
            active=bool(ligne.active),
        )

    def lister(self) -> list[ConfigRegle]:
        """Renvoie les réglages de toutes les règles, de R1 à R5."""
        with self._moteur.connect() as connexion:
            lignes = connexion.execute(
                select(RegleTable).order_by(RegleTable.nom_regle)
            ).all()
        return [self._config(ligne) for ligne in lignes]

    def trouver(self, nom_regle: str) -> ConfigRegle | None:
        """Renvoie les réglages d'une règle, ou None si elle n'existe pas."""
        requete = select(RegleTable).where(RegleTable.nom_regle == nom_regle.upper())
        with self._moteur.connect() as connexion:
            ligne = connexion.execute(requete).first()
        return self._config(ligne) if ligne else None

    def modifier(
        self,
        nom_regle: str,
        seuil: float | None = None,
        gravite: str | None = None,
        active: bool | None = None,
    ) -> ConfigRegle | None:
        """Modifie les réglages d'une règle ; un réglage à None est conservé.

        Args:
            nom_regle: code de la règle, sans tenir compte de la casse.
            seuil: nouveau seuil, strictement positif.
            gravite: « warning » ou « critical ».
            active: True pour activer la règle, False pour la désactiver.

        Returns:
            Les réglages après modification, ou None si la règle est inconnue.

        Raises:
            ValueError: le seuil ou la gravité n'est pas valide.
        """
        if seuil is not None and seuil <= 0:
            raise ValueError("Le seuil doit être strictement positif")
        if gravite is not None and gravite not in Regle.GRAVITES:
            raise ValueError(f"Gravité inconnue : {gravite}")
        valeurs = {
            nom: valeur
            for nom, valeur in (
                ("seuil", seuil),
                ("gravite", gravite),
                ("active", active),
            )
            if valeur is not None
        }
        code = nom_regle.upper()
        if valeurs:
            with self._moteur.begin() as connexion:
                connexion.execute(
                    update(RegleTable)
                    .where(RegleTable.nom_regle == code)
                    .values(**valeurs)
                )
        return self.trouver(code)

    def moteur_configure(self) -> MoteurRegles:
        """Renvoie un moteur dont les règles portent les réglages en vigueur."""
        moteur = MoteurRegles()
        moteur.configurer(self.lister())
        return moteur
