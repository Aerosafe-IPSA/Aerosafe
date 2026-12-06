# AeroSafe
![CI](https://github.com/aerosafe-ipsa/aerosafe/actions/workflows/ci.yml/badge.svg)

Application de surveillance et d'analyse des données aéronautiques issues d'[OpenSky Network](https://opensky-network.org/), avec détection automatique de situations anormales.

Projet fil rouge du cours de Génie Logiciel et Développement Opérationnel — IPSA Bachelor 3.

## Ce que fait l'application

1. **Collecte** : toutes les 60 secondes, les positions des avions au-dessus de la France sont lues sur OpenSky et enregistrées en base.
2. **Détection** : cinq règles (R1 à R5) comparent chaque avion en vol à un seuil : perte de contact, position trop ancienne, variation brutale d'altitude, de vitesse ou de cap. Chaque dépassement devient une alerte, avec sa gravité et son explication.
3. **Analyse par IA** : un modèle Isolation Forest apprend ce qu'est un vol ordinaire et signale ceux qui s'en écartent, y compris quand aucune règle ne se déclenche.
4. **Interface web** : recherche d'un avion, fiche avec trajet sur une carte, courbes et statistiques de vol ; pour le superviseur, tableau de bord, alertes, règles et comptes.

| Rôle | Ce qu'il peut faire |
|---|---|
| Utilisateur | Rechercher un avion, consulter sa fiche, son trajet, ses statistiques et ses alertes |
| Superviseur | En plus : tableau de bord, filtrer et traiter les alertes, régler ou désactiver les règles, lancer l'analyse par IA, nommer un autre superviseur |

## Équipe et méthode

Projet réalisé en **Scrum** par Tov (Scrum Master), Lucas (Product Owner), Teddy et Ryan.

- Rôles et référents : [`docs/scrum/equipe.md`](docs/scrum/equipe.md)
- Méthode, calendrier des sprints et Definition of Done : [`docs/scrum/methode.md`](docs/scrum/methode.md)
- Comptes rendus de sprint : [`docs/scrum/sprints/`](docs/scrum/sprints/)
- Cahiers des charges successifs : [`docs/cahier-des-charges/`](docs/cahier-des-charges/)
- Conception : [`docs/conception/`](docs/conception/)
- Contribuer (branches, commits, pull requests) : [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Versions : [`CHANGELOG.md`](CHANGELOG.md)

## Lancer avec Docker

Une seule commande démarre la base, l'API (qui sert aussi l'interface) et le collecteur.

1. Copier `.env.example` en `.env` (sous PowerShell : `copy .env.example .env`), puis remplir les mots de passe, les identifiants OpenSky et `JWT_SECRET`.
2. Lancer l'application :

```bash
docker compose up --build -d
docker compose ps
docker compose logs collector
```

3. Ouvrir http://localhost:8000/ (la documentation de l'API est sur http://localhost:8000/docs) et se connecter avec un compte de démonstration :

| Adresse | Mot de passe | Rôle | Arrive sur |
|---|---|---|---|
| `superviseur@aerosafe.fr` | `Superviseur-2026` | superviseur | le tableau de bord |
| `utilisateur@aerosafe.fr` | `Utilisateur-2026` | utilisateur | la recherche |

Ces deux comptes sont créés au démarrage de l'API à partir du fichier `.env` (variables `COMPTES_DEMO` et `DEMO_…`, voir `.env.example`). Leurs mots de passe ne sont pas dans le code : pour les changer ou désactiver ces comptes, modifier `.env` avant le premier démarrage (`COMPTES_DEMO=non`).

4. Pour d'autres comptes : la page **Créer un compte**, accessible depuis la page de connexion, crée un compte utilisateur. Un superviseur peut ensuite le nommer superviseur depuis la page **Comptes**.

Pour tout arrêter : `docker compose down` (les données sont conservées).

## Données de secours pour la démo

Si OpenSky ne répond pas, on peut remplir la base avec environ 3 heures de positions réelles déjà enregistrées (`data/demo/positions.csv`), puis leur appliquer les règles :

```bash
docker compose exec api python -m collector.donnees_demo charger
docker compose exec api python -m collector.rejeu
```

Les positions et les alertes déjà présentes sont ignorées : on peut lancer ces commandes plusieurs fois sans créer de doublon. L'analyse par IA se lance ensuite depuis le tableau de bord.

Pour remplacer ces données par une nouvelle collecte : `python -m collector.donnees_demo exporter`.

## Lancer sans Docker

Seule la base tourne alors dans Docker ; la collecte et l'API se lancent à la main, ce qui est pratique pour développer.

```bash
docker compose up -d db
pip install -r requirements.txt
python -m collector
uvicorn backend.main:app --reload
```

- `python -m collector` interroge OpenSky toutes les 60 secondes, enregistre les positions et applique les règles (voir [`collector/`](collector/README.md)).
- `uvicorn backend.main:app --reload` lance l'API ; sa documentation est sur http://127.0.0.1:8000/docs (voir [`backend/`](backend/README.md)).
- L'interface web est servie par l'API : http://127.0.0.1:8000/ (voir [`frontend/`](frontend/README.md)).

## Vérifier le code et suivre l'application

```bash
pip install ruff pytest
ruff check .
pytest
```

- À chaque pull request, l'intégration continue lance ruff et pytest. Les tests doivent passer pour fusionner dans `main`.
- http://localhost:8000/health répond sans connexion : 200 quand l'application et sa base répondent, 503 sinon. Docker s'en sert pour savoir si le service `api` est prêt.

## Documentation du code

La documentation de `backend` et de `collector` est générée avec [pdoc](https://pdoc.dev/) à partir des docstrings, puis publiée sur GitHub Pages à chaque fusion dans `main` : https://aerosafe-ipsa.github.io/Aerosafe/

Pour la générer chez soi :

```bash
pip install pdoc
python -m pdoc backend collector -o site
```

Le dossier `site/` n'est pas versionné.
