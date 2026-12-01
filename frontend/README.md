# Frontend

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
