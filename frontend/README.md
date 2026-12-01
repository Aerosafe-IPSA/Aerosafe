# Frontend

Interface web : connexion, recherche, fiche avion et tableau de bord (carte Leaflet).

Les pages sont servies par l'API, sous `/app`. Une fois l'API lancée (`uvicorn backend.main:app --reload`), ouvrir http://127.0.0.1:8000/ : la racine renvoie vers la page de connexion.

## Les pages

| Page | Accès | Données demandées à l'API |
|---|---|---|
| `login.html` | tout le monde | `POST /login` ; un superviseur arrive sur le dashboard, un utilisateur sur la recherche |
| `inscription.html` | tout le monde | `POST /register` : crée un compte utilisateur, puis le connecte |
| `recherche.html` | compte connecté | `GET /aircraft?q=` à chaque frappe ; le code d'un avion mène à sa fiche |
| `fiche-avion.html?icao24=39bd24` | compte connecté | Fiche, trajet et alertes de l'avion ; `?demo` affiche un vol fictif sans appeler l'API |
| `dashboard.html` | superviseur | `GET /stats`, `GET /alerts` et `GET /aircraft`, rechargés chaque minute |

Les textes venus de l'API sont toujours placés dans la page avec `textContent` (ou échappés), jamais collés tels quels dans du HTML.

## Appeler l'API depuis une page

Toutes les pages utilisent la classe `ClientApi` de `api.js`, qui envoie le jeton de connexion avec chaque requête :

```html
<script src="api.js?v=1.1.0"></script>
<script>
const api = new ClientApi();

async function afficher() {
  const compte = await api.exigerConnexion();
  const avions = await api.appeler("/aircraft?q=afr");
}

afficher();
</script>
```

| Méthode | Rôle |
|---|---|
| `inscrire(email, motDePasse)` | Crée un compte utilisateur ; renvoie `null` si c'est fait, sinon le message à afficher |
| `connecter(email, motDePasse)` | Connecte la personne ; renvoie son compte (`email`, `role`) ou `null` si les identifiants sont faux |
| `exigerConnexion(role)` | À appeler au chargement d'une page protégée ; renvoie vers la connexion sans jeton valide |
| `appeler(chemin)` | Appelle une route de l'API ; renvoie `null` si la ressource n'existe pas |
| `deconnecter()` | Oublie le jeton et revient à la connexion |

Le `?v=1.1.0` qui suit `api.js` oblige le navigateur à charger la version en cours plutôt qu'une ancienne copie : changer ce numéro quand `api.js` reçoit une nouvelle méthode.

Les pages de connexion et d'inscription partagent la feuille de style `connexion.css`.

Aucun mot de passe ne doit figurer dans une page : la vérification se fait côté serveur, par `POST /login`.
