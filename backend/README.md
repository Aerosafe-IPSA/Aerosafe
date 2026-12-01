# Backend

API REST (FastAPI) et accès à la base PostgreSQL. Tout le code est organisé en classes.

| Fichier | Classe | Rôle |
|---|---|---|
| `bdd.py` | `BaseDeDonnees`, `AircraftTable`, `ObservationTable`, `UtilisateurTable`, `AlerteTable` | Connexion à la base et tables (historique, comptes, alertes) |
| `depot_aeronefs.py` | `DepotAeronefs` | Lecture en base : recherche, fiche et trajet d'un aéronef |
| `schemas_aeronefs.py` | `ResumeAeronef`, `FicheAeronef`, `PositionTrajet` | Format des réponses de l'API |
| `api_aeronefs.py` | `ApiAeronefs` | Routes `/aircraft` |
| `security.py` | `ServiceAuthentification` | Hachage bcrypt des mots de passe et jetons JWT |
| `utilisateur.py` | `Utilisateur` | Compte et rôle (classe du diagramme de classes) |
| `depot_utilisateurs.py` | `DepotUtilisateurs` | Lecture et création des comptes (table `app_user`) |
| `schemas.py` | `LoginRequest`, `InscriptionRequest`, `TokenResponse`, `UtilisateurInfo` | Format des échanges de connexion et d'inscription |
| `api_connexion.py` | `ApiConnexion`, `GardeAcces` | Routes `/login`, `/me`, `/superviseur` et contrôle d'accès |
| `creer_compte.py` | `CreateurCompte` | Création d'un compte en ligne de commande |
| `comptes_demo.py` | `ComptesDemo` | Crée au démarrage les deux comptes de démonstration décrits dans `.env` |
| `rules/` | `Regle`, `R1DelaiContact` à `R5ChangementCap`, `MoteurRegles`, `Alerte` | Règles de détection R1 à R5 et moteur qui les applique à un aéronef |
| `depot_alertes.py` | `DepotAlertes` | Enregistre les alertes sans doublon, les relit et calcule les chiffres du tableau de bord |
| `schemas_alertes.py` | `AlerteVue`, `Statistiques` | Format des réponses de l'API pour les alertes |
| `api_alertes.py` | `ApiAlertes` | Routes `/alerts`, `/stats` et `/aircraft/{icao24}/alerts` |
| `pages_interface.py` | `PagesInterface` | Sert les pages de l'interface en les faisant toujours revérifier par le navigateur |
| `application.py` | `ApplicationAeroSafe` | Assemble l'application et branche les routes |
| `main.py` | — | Point d'entrée pour uvicorn |
| `detection_ia.py` | `DetecteurAnomaliesIA`, `LecteurObservations`, `AnalyseIA`, `ComparaisonReglesIA` | Module IA (bonus) : score d'anomalie et comparaison avec les règles |

## Lancer l'API

```bash
docker compose up -d db
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

`docker compose up -d db` ne démarre que la base. Pour lancer toute l'application d'un coup (base, API et collecte), voir « Lancer avec Docker » dans le README principal.

La documentation interactive est générée automatiquement : http://127.0.0.1:8000/docs

## Routes

| Route | Réponse |
|---|---|
| `GET /aircraft?q=afr&limite=50` | Aéronefs dont le code ICAO24 ou l'indicatif contient `q` (sans tenir compte de la casse), du plus récemment vu au plus ancien, avec leur statut et leur dernière position connue |
| `GET /aircraft/{icao24}` | Fiche d'un aéronef : identité, statut, dernière position, nombre de positions ; 404 s'il est inconnu |
| `GET /aircraft/{icao24}/trajectory?minutes=30` | Positions triées par date, sur les `minutes` qui précèdent la dernière position (tout l'historique par défaut) ; 404 s'il est inconnu |

| `GET /aircraft/{icao24}/alerts?limite=50` | Alertes de cet aéronef, de la plus récente à la plus ancienne ; liste vide s'il n'en a aucune |
| `GET /alerts?limite=50&icao24=` | Alertes de tous les aéronefs, de la plus récente à la plus ancienne, avec l'indicatif ; `icao24` pour n'en garder qu'un |
| `GET /stats` | Nombre d'aéronefs suivis et d'alertes, au total et pour chaque règle R1 à R5 |

Une alerte contient la règle déclenchée (`nom_regle`), sa date (`date_heure`), la valeur observée, le seuil, un message qui l'explique et son statut.

Le statut vaut « Au sol », « Contact perdu » (aucun message depuis plus de 5 minutes, comme la règle R1) ou « En vol ». Les unités sont celles d'OpenSky (mètres, m/s, degrés) et les dates sont en UTC.

## Connexion et rôles

Toutes les routes, sauf `POST /login` et `POST /register`, exigent un jeton (exigence BNF-03).

1. Ajouter `JWT_SECRET` dans `.env` (voir `.env.example`).
2. Créer un compte ; le mot de passe est demandé sans s'afficher :

```bash
python -m backend.creer_compte superviseur@aerosafe.fr superviseur
python -m backend.creer_compte utilisateur@aerosafe.fr
```

3. Se connecter : `POST /login` avec `{"email": "...", "mot_de_passe": "..."}` renvoie un `access_token`.
4. Envoyer ce jeton dans l'en-tête `Authorization: Bearer <jeton>` des autres requêtes. Dans `/docs`, le bouton **Authorize** le fait pour toutes les routes.

| Route | Accès | Réponse |
|---|---|---|
| `POST /register` | tout le monde | Crée un compte **utilisateur** (jamais superviseur) ; mot de passe de 8 caractères au moins ; 409 si l'adresse est déjà prise |
| `POST /login` | tout le monde | Jeton JWT ; 401 si l'adresse ou le mot de passe est faux, sans préciser lequel |
| `GET /me` | compte connecté | Adresse et rôle du compte |
| `GET /superviseur` | superviseur | 403 pour un simple utilisateur |
| `GET /aircraft…` | compte connecté | Voir plus haut ; 401 sans jeton |
| `GET /alerts`, `GET /stats` | superviseur | Données du tableau de bord ; 403 pour un simple utilisateur |

Les mots de passe sont hachés avec bcrypt et ne sont jamais stockés ni renvoyés en clair.

**Comptes de démonstration.** Avec `COMPTES_DEMO=oui` dans `.env`, l'API crée au démarrage un compte superviseur et un compte utilisateur (variables `DEMO_SUPERVISEUR_…` et `DEMO_UTILISATEUR_…`, valeurs d'exemple dans `.env.example`). Un compte déjà présent n'est jamais modifié. Hors démonstration, mettre `COMPTES_DEMO=non`.

## Ajouter des routes

Créer une classe d'API sur le modèle d'`ApiAeronefs`, puis ajouter son routeur dans `ApplicationAeroSafe._brancher_routes()`. Pour la protéger, passer `dependencies=[Depends(connexion.garde.verifier)]` (compte connecté) ou `connexion.garde_superviseur.verifier` (superviseur seulement).

## Module IA (bonus)

Un modèle **Isolation Forest** (scikit-learn) est entraîné sur l'historique des positions, sans données étiquetées : il apprend seul ce qu'est un vol ordinaire et donne à chaque observation un score d'anomalie entre 0 et 1.

```bash
python -m backend.detection_ia
```

La commande entraîne le modèle sur la base, puis affiche :

- la **comparaison avec les règles R1 à R5** : observations signalées par les deux approches, par les règles seules, par l'IA seule, et taux d'accord ;
- les dix observations les plus atypiques, avec les règles qu'elles dépassent.

Le modèle utilise sept valeurs par observation : altitude, vitesse, taux vertical, variation de vitesse et de cap depuis l'observation précédente, durée depuis le dernier contact et ancienneté de la position. Il faut au moins 50 observations en base.

Les deux approches se complètent : les règles expliquent toujours pourquoi elles se déclenchent, alors que l'IA repère aussi des vols inhabituels qu'aucun seuil ne couvre, sans pouvoir dire pourquoi. La comparaison recalcule les dépassements à partir des seuils de départ du cahier des charges ; elle ne lit pas les alertes enregistrées dans la table `alert`.

