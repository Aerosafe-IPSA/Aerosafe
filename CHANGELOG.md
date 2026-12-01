# Journal des versions

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/). Une version par sprint ayant livré du code.

## [v1.2.0] — 1er décembre 2026 — Sprint 8

Les exigences Should et Could du cahier des charges (BF-08 à BF-11) sont livrées, et tout ce que fait l'API se pilote depuis l'interface.

### Ajouté
- **Réglages des règles (BF-09)** : page « Règles » réservée au superviseur, routes `GET /rules` et `PATCH /rules/{code}`. Seuil, gravité et activation sont enregistrés dans la table `rule` et relus à chaque collecte, sans redémarrage (classes `DepotRegles`, `ApiRegles`).
- **Traitement des alertes (BF-08)** : page « Alertes » avec filtres par règle, statut, gravité et avion ; une alerte se marque « traitée » ou se rouvre (`PATCH /alerts/{id}`). Une alerte n'est jamais supprimée.
- **Gravité (BF-10)** : chaque alerte porte le niveau de sa règle, « warning » ou « critical ».
- **IA dans l'application (BF-11)** : le superviseur lance l'analyse depuis le tableau de bord (`POST /ia/analyse`). Les observations jugées atypiques par le modèle deviennent des alertes « IA », et le bilan de la comparaison avec les règles est conservé (`GET /ia`, classes `ServiceIA`, `ApiIA`, table `analyse_ia`).
- **Statistiques de vol** : distance parcourue, durée d'observation, altitude et vitesse minimales, maximales et moyennes (`GET /aircraft/{icao24}/stats`, classe `StatistiquesVol`), affichées sur la fiche de l'avion.
- **Gestion des comptes** : page « Comptes » ; un superviseur en nomme un autre (`GET /users`, `PATCH /users/{email}`, classe `ApiComptes`).
- **Suivi** : route publique `GET /health`, utilisée par Docker pour savoir si l'application répond (classe `ApiSante`).

### Modifié
- Toutes les pages partagent le même bandeau et le même style (`aerosafe.css`, `interface.js`). Le bandeau n'affiche à chacun que les pages auxquelles il a droit : le menu « Règles » n'est visible que du superviseur.
- Tableau de bord : alertes en cours et traitées, alertes par règle, carte avec une couleur par statut.
- Recherche : filtre par statut.
- Les règles ne s'appliquent plus aux aéronefs au sol. Sur les données de secours, le roulage produisait 42 % des alertes.
- Leaflet et Chart.js sont servis par l'application (`frontend/vendor`) : les pages ne dépendent plus d'un site extérieur, sauf pour le fond de carte.
- Les données de secours sont gérées par la classe `DonneesDemo` ; le fichier `data/demo/positions.csv` fait partie de l'image Docker.

### Limites connues
- La documentation du code en ligne (#32) n'est pas livrée.
- Un changement de rôle s'applique à la prochaine connexion du compte : le rôle est inscrit dans le jeton.
- Le fond de carte vient d'OpenStreetMap : sans accès à Internet, les points s'affichent sur un fond gris.

## [v1.1.0] — 1er décembre 2026

### Ajouté
- Page de création de compte (`inscription.html`) et route `POST /register` : le compte créé a toujours le rôle utilisateur, avec un mot de passe de 8 caractères au moins.
- Comptes de démonstration (un superviseur, un utilisateur) créés au démarrage de l'API à partir du fichier `.env` (classe `ComptesDemo`) ; aucun mot de passe dans le code.

### Modifié
- Nouvelle page de connexion, avec une feuille de style commune à la connexion et à l'inscription (`connexion.css`).

### Corrigé
- Après une mise à jour, le navigateur gardait l'ancienne version des pages et de `api.js`, et la création de compte ne faisait rien tant que la page n'était pas rechargée de force. Les fichiers de l'interface sont maintenant servis avec `Cache-Control: no-cache` (classe `PagesInterface`), et les pages chargent `api.js?v=1.1.0`. Une erreur pendant la connexion ou l'inscription s'affiche désormais sous le bouton.

## [v1.0.0] — 1er décembre 2026 — Sprints 6 et 7

Version rendue le 1er décembre : l'application collecte, détecte, enregistre et affiche, et démarre avec `docker compose up`.

### Ajouté
- Connexion par jeton JWT avec deux rôles, utilisateur et superviseur (`POST /login`, `GET /me`) ; mots de passe hachés avec bcrypt ; création d'un compte par `python -m backend.creer_compte`.
- Règles R3 (variation d'altitude), R4 (variation de vitesse) et R5 (changement de cap). Chaque règle renvoie une `Alerte` qui explique son déclenchement : valeur observée, seuil et message.
- Enregistrement des alertes pendant la collecte (table `alert`, classe `DepotAlertes`), sans doublon : la même règle ne signale pas le même aéronef deux fois en dix minutes.
- `python -m collector.rejeu` : applique les règles aux positions déjà en base.
- Routes `GET /alerts` et `GET /stats` (superviseur), `GET /aircraft/{icao24}/alerts` ; `GET /aircraft` renvoie la dernière position connue.
- Interface servie par l'API sous `/app`, avec la classe JavaScript `ClientApi` : pages de connexion, de recherche, fiche d'un avion (trajet sur une carte, courbes d'altitude, de vitesse et de cap, alertes) et dashboard du superviseur.
- Données de secours pour la démonstration : `python -m collector.donnees_demo charger` (environ 3 heures de positions réelles).
- `docker compose up` démarre la base, l'API et la collecte (`Dockerfile`, services `api` et `collector`).
- Bonus : détection d'anomalies par Isolation Forest et comparaison avec les règles (`python -m backend.detection_ia`).

### Modifié
- Toutes les routes de données exigent un jeton ; seule `POST /login` est publique.
- Les règles R1 et R2 comparent à l'heure de l'observation et non plus à l'heure courante ; une valeur absente ne déclenche plus d'alerte.
- Les pages de connexion et de recherche lisent l'API : plus aucun mot de passe ni donnée d'exemple dans les pages.

### Limites connues
- Stories non livrées : seuils modifiables depuis l'interface (#29), filtrage et traitement des alertes (#30), documentation du code en ligne (#32), niveau de gravité des alertes (#36).
- Les règles ne distinguent pas les aéronefs au sol : le roulage déclenche des alertes R4 et R5.
- Une alerte reste au statut « en cours » : sa clôture fait partie de #30.

## [v0.4.0] — 23 novembre 2026 — Sprints 4 et 5

### Ajouté
- Collecte OpenSky toutes les 60 secondes (`python -m collector`) : classe `CollecteurOpenSky`, accès OAuth2 ou anonyme, erreurs gérées sans arrêt du service.
- Historique des positions en base : classes `BaseDeDonnees` et `DepotPositions`, tables `aircraft` et `observation`, aucune observation en double.
- API FastAPI (`uvicorn backend.main:app`) : `GET /aircraft?q=`, `GET /aircraft/{icao24}` et `GET /aircraft/{icao24}/trajectory`.
- Moteur de règles : classe abstraite `Regle`, règles R1 (délai de contact) et R2 (position ancienne), classe `MoteurRegles`.
- Pages de connexion et de recherche (`frontend/`), encore statiques.
- Intégration continue : ruff et pytest lancés à chaque pull request, obligatoires pour fusionner dans `main`.

### Supprimé
- Script `ingestion/test_opensky.py`, remplacé par le collecteur.

## [v0.3.0] — 9 novembre 2026 — Sprint 3

### Ajouté
- Nouveau dépôt public dans l'organisation `aerosafe-ipsa`, branche `main` protégée.
- Méthode Scrum documentée (`docs/scrum/`), modèles d'issue et de pull request, guide de contribution.
- Script de test de l'API OpenSky réimporté depuis l'ancien dépôt (`ingestion/test_opensky.py`).
- Conception : diagrammes de cas d'utilisation, de classes et de séquence (`docs/conception/`).
- Maquettes des écrans de connexion, recherche, fiche aéronef et dashboard (`docs/conception/maquettes/`).
- Cahier des charges V3, avec les versions V1 et V2 (`docs/cahier-des-charges/`).
- Structure du projet (`backend/`, `collector/`, `frontend/`, `tests/`) et base PostgreSQL lancée par Docker Compose.

## Sprint 2 — 21 octobre 2026 (ancien dépôt `tovkadosh/aerosafe`, archivé)

- Squelette du projet et script de test de l'API OpenSky (OAuth2, zone France). Réimporté dans ce dépôt au sprint 3.
