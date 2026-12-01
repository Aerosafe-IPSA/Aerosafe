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
Interface web : connexion, recherche, fiche avion, et pour le superviseur tableau de bord, alertes, règles et comptes.

Les pages sont servies par l'API, sous `/app`. Une fois l'API lancée (`uvicorn backend.main:app --reload`), ouvrir http://127.0.0.1:8000/ : la racine renvoie vers la page de connexion.

## Les pages

| Page | Accès | Ce qu'elle fait | Données demandées à l'API |
|---|---|---|---|
| `login.html` | tout le monde | Connexion ; un superviseur arrive sur le tableau de bord, un utilisateur sur la recherche | `POST /login` |
| `inscription.html` | tout le monde | Crée un compte utilisateur, puis le connecte | `POST /register` |
| `recherche.html` | compte connecté | Recherche par code ICAO24 ou indicatif, filtre par statut ; les avions trouvés s'affichent sur une carte et dans une liste, avec leur nombre par statut | `GET /aircraft?q=` à chaque frappe |
| `fiche-avion.html?icao24=39bd24` | compte connecté | Dernier état, trajet sur la carte, courbes, statistiques de vol et alertes de l'avion ; `?demo` affiche un vol fictif sans appeler l'API | `GET /aircraft/{icao24}`, `/trajectory`, `/stats`, `/alerts` |
| `dashboard.html` | superviseur | Chiffres clés, alertes par règle, analyse par IA, carte, dernières alertes ; rechargé chaque minute | `GET /stats`, `/alerts`, `/aircraft`, `/ia` ; `POST /ia/analyse` |
| `alertes.html` | superviseur | Filtrer les alertes (règle, statut, gravité, avion) et les marquer traitées (BF-08) | `GET /alerts`, `PATCH /alerts/{id}` |
| `regles.html` | superviseur | Modifier un seuil ou une gravité, activer ou désactiver une règle (BF-09) | `GET /rules`, `PATCH /rules/{code}` |
| `comptes.html` | superviseur | Voir les comptes, nommer un superviseur | `GET /users`, `PATCH /users/{email}` |

Le bandeau n'affiche à chacun que les pages auxquelles il a droit : un utilisateur ne voit que la recherche. Ce n'est qu'un confort : c'est l'API qui refuse les données (403) à un compte qui n'a pas le rôle.

## Les fichiers communs

| Fichier | Rôle |
|---|---|
| `api.js` | Classe `ClientApi` : garde le jeton de connexion et l'envoie avec chaque requête |
| `interface.js` | Classes `PageAeroSafe` (connexion exigée, bandeau, messages), `Etiquette` (statuts, règles, gravité) et `Format` (nombres, dates, durées) |
| `aerosafe.css` | Style des pages de l'application |
| `connexion.css` | Style des pages de connexion et d'inscription |
| `vendor/` | Leaflet (cartes) et Chart.js (courbes), servis par l'application : voir `vendor/README.md` |

Chaque page est une classe (`PageRecherche`, `PageDashboard`, `PageAlertes`…) qui se sert de ces fichiers :

```html
<link rel="stylesheet" href="aerosafe.css?v=1.2.0">
<script src="api.js?v=1.2.0"></script>
<script src="interface.js?v=1.2.0"></script>
<script>
class PageExemple {
  constructor() {
    this.api = new ClientApi();
    // Deuxième valeur : la page à souligner dans le bandeau.
    // Troisième valeur, facultative : "superviseur" pour réserver la page.
    this.page = new PageAeroSafe(this.api, "recherche");
  }

  async demarrer() {
    if (await this.page.ouvrir() === null) {
      return;
    }
    const avions = await this.api.appeler("/aircraft?q=afr");
  }
}

new PageExemple().demarrer();
</script>
```

| Méthode de `ClientApi` | Rôle |
|---|---|
| `inscrire(email, motDePasse)` | Crée un compte utilisateur ; renvoie `null` si c'est fait, sinon le message à afficher |
| `connecter(email, motDePasse)` | Connecte la personne ; renvoie son compte (`email`, `role`) ou `null` si les identifiants sont faux |
| `exigerConnexion(role)` | Renvoie le compte connecté ; renvoie vers la connexion sans jeton valide |
| `appeler(chemin)` | Lit une route de l'API ; renvoie `null` si la ressource n'existe pas |
| `envoyer(methode, chemin, corps)` | Envoie une modification (`POST` ou `PATCH`) |
| `deconnecter()` | Oublie le jeton et revient à la connexion |

## Trois règles

- Un texte venu de l'API est toujours placé dans la page avec `textContent`, jamais collé dans du HTML.
- Aucun mot de passe ne figure dans une page : la vérification se fait côté serveur, par `POST /login`.
- Le `?v=1.2.0` qui suit les fichiers communs oblige le navigateur à charger la version en cours plutôt qu'une ancienne copie : changer ce numéro quand l'un d'eux change.
