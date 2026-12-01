# AeroSafe
![CI](https://github.com/aerosafe-ipsa/aerosafe/actions/workflows/ci.yml/badge.svg)

Application de surveillance et d'analyse des données aéronautiques issues d'[OpenSky Network](https://opensky-network.org/), avec détection automatique de situations anormales.

Projet fil rouge du cours de Génie Logiciel et Développement Opérationnel — IPSA Bachelor 3.

## Équipe et méthode

Projet réalisé en **Scrum** par Tov (Scrum Master), Lucas (Product Owner), Teddy et Ryan.

- Rôles et référents : [`docs/scrum/equipe.md`](docs/scrum/equipe.md)
- Méthode, calendrier des sprints et Definition of Done : [`docs/scrum/methode.md`](docs/scrum/methode.md)
- Comptes rendus de sprint : [`docs/scrum/sprints/`](docs/scrum/sprints/)
- Cahiers des charges successifs : [`docs/cahier-des-charges/`](docs/cahier-des-charges/)
- Conception : [`docs/conception/`](docs/conception/)
- Contribuer (branches, commits, pull requests) : [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Versions : [`CHANGELOG.md`](CHANGELOG.md)

## Lancer la base de données

1. Copier le fichier d'exemple de configuration :

```bash
cp .env.example .env
```

   Sous PowerShell, utiliser `copy .env.example .env`. Ouvrir ensuite `.env` et remplacer `POSTGRES_PASSWORD` par un mot de passe de votre choix.

2. Démarrer la base :

```bash
docker compose up -d
```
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

4. Pour d'autres comptes : la page **Créer un compte**, accessible depuis la page de connexion, crée un compte utilisateur. Un compte superviseur se crée en ligne de commande (le mot de passe est demandé ensuite, sans s'afficher) :

```bash
docker compose exec api python -m backend.creer_compte autre.superviseur@aerosafe.fr superviseur
```

Pour tout arrêter : `docker compose down` (les données sont conservées).
## Lancer la collecte et l'API

Une fois la base démarrée :

```bash
pip install -r requirements.txt
python -m collector
uvicorn backend.main:app --reload
```

- `python -m collector` interroge OpenSky toutes les 60 secondes et enregistre les positions en base (voir [`collector/`](collector/README.md)).
- `uvicorn backend.main:app --reload` lance l'API ; sa documentation est sur http://127.0.0.1:8000/docs (voir [`backend/`](backend/README.md)).
- L'interface web est servie par l'API : http://127.0.0.1:8000/ (voir [`frontend/`](frontend/README.md)).

## Données de secours pour la démo

Si OpenSky ne répond pas, on peut remplir la base avec environ 3 heures de données déjà enregistrées (`data/demo/positions.csv`) :

```bash
python -m collector.donnees_demo charger
```

Les positions déjà présentes sont ignorées : on peut lancer la commande plusieurs fois sans créer de doublon.

Pour remplacer ces données par une nouvelle collecte : `python -m collector.donnees_demo exporter`.

## Vérifier le code

```bash
pip install ruff pytest
ruff check .
pytest
```

