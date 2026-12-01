# Frontend

Interface web d'AeroSafe : connexion, recherche, fiche d'un aéronef et dashboard superviseur. Pages HTML statiques, sans étape de compilation ; les cartes utilisent Leaflet et les graphiques Chart.js (chargés depuis cdnjs).

## Lancer

```bash
# 1. L'API (depuis la racine du dépôt)
uvicorn backend.main:app --reload

# 2. Le frontend, dans un autre terminal
python -m http.server 8080 --directory frontend
```

Puis ouvrir <http://localhost:8080/login.html>.

Les pages doivent être servies en `http://` (pas ouvertes en `file://`) : l'API n'accepte par défaut que les pages servies depuis `localhost` ou `127.0.0.1` (variable `AEROSAFE_ORIGINES` du `.env` pour en autoriser d'autres).

### Mode démo

Les boutons **Démo utilisateur** et **Démo superviseur** de la page de connexion ouvrent l'application avec des données fictives, sans API ni compte. Ces données reprennent celles des maquettes et sont cohérentes d'une page à l'autre.

## Pages

| Page | Rôle | Issue | Contenu |
|---|---|---|---|
| `login.html` | Tous | #25 | Connexion par `POST /login`, redirection selon le rôle, message d'erreur qui ne révèle pas quel champ est faux |
| `recherche.html` | Tous | #26 | Recherche par indicatif ou code ICAO24 pendant la frappe (`GET /aircraft?q=`), résultats cliquables |
| `fiche-avion.html?icao24=…` | Tous | #27 | Dernier état, trajet sur carte, courbes altitude / vitesse / cap, alertes de l'avion |
| `dashboard.html` | Superviseur | #28 | Chiffres clés, carte de tous les aéronefs, tableau filtrable des alertes en cours, actualisation toutes les 30 s |

## Organisation

```
frontend/
├── css/aerosafe.css   couleurs, en-tête, panneaux, tableaux, étiquettes, formulaires
├── js/commun.js       session et rôles, appels à l'API (jeton JWT), en-tête, mise en forme
├── js/demo.js         données fictives du mode démo
└── *.html             une page par écran ; chaque page ne contient que son propre code
```

- **Session** : le jeton renvoyé par `/login` est gardé dans `sessionStorage` (il disparaît à la fermeture de l'onglet) et envoyé dans l'en-tête `Authorization: Bearer`. Un 401 renvoie vers la connexion.
- **Rôles** : `exigerSession()` redirige vers la connexion sans session, et un utilisateur qui ouvre le dashboard est renvoyé vers la recherche. Après connexion, on revient sur la page demandée.
- **Routes à venir** : `/login` (#18) et `/alerts` (#30) ne sont pas encore sur `main`. Les pages l'indiquent clairement et restent utilisables sans elles.
- **Adresse de l'API** : `http://localhost:8000` par défaut ; pour en changer sans toucher au code, exécuter dans la console du navigateur `localStorage.setItem("aerosafe.api", "http://autre-adresse:8000")`.
