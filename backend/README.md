# Backend

API REST (FastAPI) et accès à la base PostgreSQL. Tout le code est organisé en classes.

| Fichier | Classe | Rôle |
|---|---|---|
| `bdd.py` | `BaseDeDonnees`, `AircraftTable`, `ObservationTable`, `UtilisateurTable`, `AlerteTable`, `RegleTable`, `AnalyseIaTable` | Connexion à la base et tables (historique, comptes, alertes, réglages des règles, analyses par IA) |
| `depot_aeronefs.py` | `DepotAeronefs` | Lecture en base : recherche, fiche et trajet d'un aéronef |
| `schemas_aeronefs.py` | `ResumeAeronef`, `FicheAeronef`, `PositionTrajet`, `StatistiquesVolVue` | Format des réponses de l'API |
| `statistiques_vol.py` | `StatistiquesVol` | Distance, durée, altitude et vitesse d'un trajet |
| `api_aeronefs.py` | `ApiAeronefs` | Routes `/aircraft` |
| `security.py` | `ServiceAuthentification` | Hachage bcrypt des mots de passe et jetons JWT |
| `utilisateur.py` | `Utilisateur` | Compte et rôle (classe du diagramme de classes) |
| `depot_utilisateurs.py` | `DepotUtilisateurs` | Lecture, création et changement de rôle des comptes (table `app_user`) |
| `schemas.py` | `LoginRequest`, `InscriptionRequest`, `TokenResponse`, `UtilisateurInfo`, `ChangementRole` | Format des échanges de connexion, d'inscription et de gestion des comptes |
| `api_comptes.py` | `ApiComptes` | Routes `/users`, pour le superviseur |
| `api_connexion.py` | `ApiConnexion`, `GardeAcces` | Routes `/login`, `/me`, `/superviseur` et contrôle d'accès |
| `creer_compte.py` | `CreateurCompte` | Création d'un compte en ligne de commande |
| `comptes_demo.py` | `ComptesDemo` | Crée au démarrage les deux comptes de démonstration décrits dans `.env` |
| `rules/` | `Regle`, `R1DelaiContact` à `R5ChangementCap`, `MoteurRegles`, `Alerte` | Règles de détection R1 à R5 et moteur qui les applique à un aéronef |
| `depot_regles.py` | `DepotRegles`, `ConfigRegle` | Réglages des règles enregistrés en base (table `rule`) ; fournit le moteur configuré |
| `schemas_regles.py`, `api_regles.py` | `RegleVue`, `ModificationRegle`, `ApiRegles` | Routes `/rules`, pour le superviseur |
| `depot_alertes.py` | `DepotAlertes` | Enregistre les alertes sans doublon, les relit avec des filtres, change leur statut et calcule les chiffres du tableau de bord |
| `schemas_alertes.py` | `AlerteVue`, `ChangementStatut`, `Statistiques` | Format des échanges de l'API pour les alertes |
| `api_alertes.py` | `ApiAlertes` | Routes `/alerts`, `/stats` et `/aircraft/{icao24}/alerts` |
| `pages_interface.py` | `PagesInterface` | Sert les pages de l'interface en les faisant toujours revérifier par le navigateur |
| `application.py` | `ApplicationAeroSafe` | Assemble l'application et branche les routes |
| `main.py` | — | Point d'entrée pour uvicorn |
| `detection_ia.py` | `DetecteurAnomaliesIA`, `LecteurObservations`, `AnalyseIA`, `ComparaisonReglesIA` | Module IA : score d'anomalie, alertes et comparaison avec les règles |
| `service_ia.py`, `schemas_ia.py`, `api_ia.py` | `ServiceIA`, `AnalyseIAVue`, `ApiIA` | Analyse lancée depuis l'application : routes `/ia`, pour le superviseur |
| `api_sante.py` | `ApiSante` | Route publique `/health` |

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
| `GET /aircraft/{icao24}/stats?minutes=30` | Statistiques de vol : distance parcourue (km), durée d'observation, altitude et vitesse minimales, maximales et moyennes ; le roulage au sol ne compte pas dans les moyennes |
| `GET /aircraft/{icao24}/alerts?limite=50` | Alertes de cet aéronef, de la plus récente à la plus ancienne ; liste vide s'il n'en a aucune |
| `GET /alerts?limite=50&regle=R3&statut=en cours&gravite=critical&icao24=` | Alertes de tous les aéronefs, de la plus récente à la plus ancienne, avec l'indicatif ; chaque filtre est facultatif |
| `PATCH /alerts/{id}` | Change le statut d'une alerte : `{"statut": "traitée"}` ou `{"statut": "en cours"}` |
| `GET /stats` | Nombre d'aéronefs suivis et d'alertes : au total, en cours, et pour chaque règle |
| `GET /rules` | Les cinq règles : description, unité, seuil, gravité, active ou non |
| `PATCH /rules/{code}` | Modifie un seuil, une gravité ou l'activation : `{"seuil": 20}`, `{"gravite": "warning"}`, `{"active": false}` ; appliqué à la collecte suivante |
| `GET /ia` | Bilan de la dernière analyse par IA, ou rien si aucune n'a été lancée |
| `POST /ia/analyse` | Lance une analyse sur tout l'historique et enregistre ses alertes ; 409 s'il y a moins de 50 observations |
| `GET /users` | Les comptes et leur rôle, sans aucune information sur les mots de passe |
| `PATCH /users/{email}` | Change le rôle d'un compte : `{"role": "superviseur"}` ; 409 sur son propre compte |
| `GET /health` | Sans connexion : 200 si l'application et la base répondent, 503 sinon |

Une alerte contient la règle déclenchée (`nom_regle` : R1 à R5, ou « IA »), sa date (`date_heure`), la valeur observée, le seuil, un message qui l'explique, sa gravité (`warning` ou `critical`) et son statut (« en cours » ou « traitée »).

Le statut vaut « Au sol », « Contact perdu » (aucun message depuis plus de 5 minutes, comme la règle R1) ou « En vol ». Les unités sont celles d'OpenSky (mètres, m/s, degrés) et les dates sont en UTC.

## Connexion et rôles

Toutes les routes, sauf `POST /login`, `POST /register` et `GET /health`, exigent un jeton (exigence BNF-03).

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
| `/alerts`, `/stats`, `/rules`, `/ia`, `/users` | superviseur | Supervision des alertes, des règles, de l'IA et des comptes ; 403 pour un simple utilisateur |

Les mots de passe sont hachés avec bcrypt et ne sont jamais stockés ni renvoyés en clair.

**Comptes de démonstration.** Avec `COMPTES_DEMO=oui` dans `.env`, l'API crée au démarrage un compte superviseur et un compte utilisateur (variables `DEMO_SUPERVISEUR_…` et `DEMO_UTILISATEUR_…`, valeurs d'exemple dans `.env.example`). Un compte déjà présent n'est jamais modifié. Hors démonstration, mettre `COMPTES_DEMO=non`.

## Ajouter des routes

Créer une classe d'API sur le modèle d'`ApiAeronefs`, puis ajouter son routeur dans `ApplicationAeroSafe._brancher_routes()`. Pour la protéger, passer `dependencies=[Depends(connexion.garde.verifier)]` (compte connecté) ou `connexion.garde_superviseur.verifier` (superviseur seulement).

## Module IA

Un modèle **Isolation Forest** (scikit-learn) est entraîné sur l'historique des positions, sans données étiquetées : il apprend seul ce qu'est un vol ordinaire et donne à chaque observation un score d'anomalie entre 0 et 1.

Dans l'application, le superviseur lance l'analyse depuis le tableau de bord (`POST /ia/analyse`) : chaque observation en vol jugée atypique devient une alerte « IA », enregistrée avec celles des règles, et le bilan de la comparaison est conservé. Relancer l'analyse ne crée pas de doublon.

En ligne de commande, on obtient le détail :

```bash
python -m backend.detection_ia
```

La commande entraîne le modèle sur la base, puis affiche :

- la **comparaison avec les règles R1 à R5** : observations signalées par les deux approches, par les règles seules, par l'IA seule, et taux d'accord ;
- les dix observations les plus atypiques, avec les règles qu'elles dépassent.

Le modèle utilise sept valeurs par observation : altitude, vitesse, taux vertical, variation de vitesse et de cap depuis l'observation précédente, durée depuis le dernier contact et ancienneté de la position. Il faut au moins 50 observations en base.

Les deux approches se complètent : les règles expliquent toujours pourquoi elles se déclenchent, alors que l'IA repère aussi des vols inhabituels qu'aucun seuil ne couvre, sans pouvoir dire pourquoi. La comparaison recalcule les dépassements à partir des seuils de départ du cahier des charges ; elle ne lit pas les alertes enregistrées dans la table `alert`.

