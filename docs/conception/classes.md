# AeroSafe — Diagramme de classes

> Conception POO du cœur métier : collecte des données de vol → moteur de règles R1-R5 et analyse par IA → alertes en base.
> Diagramme du sprint 3 (Ryan), mis à jour au sprint 8 avec ce qui a été construit : réglages des règles, gravité, traitement des alertes, analyse par IA, statistiques de vol.
> Sur GitHub, le rendu s'affiche automatiquement. Pour éditer/exporter : https://mermaid.live

```mermaid
classDiagram
    %% ===== Groupe Collecteur =====
    class CollecteurOpenSky {
        -str url_api
        -tuple zone
        -str jeton
        +recuperer_etats() list~EtatVol~
        +recuperer_aeronef(icao24) Aeronef
    }

    %% ===== Groupe Domaine =====
    class Aeronef {
        +str icao24
        +str callsign
        +str pays_origine
        -list~EtatVol~ historique
        +ajouter_etat(EtatVol) void
        +derniere_position() EtatVol
    }
    class EtatVol {
        +datetime horodatage
        +float latitude
        +float longitude
        +float altitude
        +float vitesse
        +float cap
        +float taux_vertical
        +datetime last_contact
        +datetime time_position
    }

    %% ===== Groupe Règles =====
    class Regle {
        <<abstract>>
        #str nom
        #float seuil
        #str gravite
        #bool active
        +evaluer(Aeronef) Alerte
        +modifier_seuil(float) void
        +modifier_gravite(str) void
        +activer(bool) void
    }
    class R1DelaiContact {
        +evaluer(Aeronef) Alerte
    }
    class R2PositionAncienne {
        +evaluer(Aeronef) Alerte
    }
    class R3VariationAltitude {
        +evaluer(Aeronef) Alerte
    }
    class R4VariationVitesse {
        +evaluer(Aeronef) Alerte
    }
    class R5ChangementCap {
        +evaluer(Aeronef) Alerte
    }
    class MoteurRegles {
        -list~Regle~ regles
        +ajouter_regle(Regle) void
        +configurer(reglages) void
        +analyser(Aeronef) list~Alerte~
    }
    class DepotRegles {
        -moteur moteur
        +lister() list~ConfigRegle~
        +modifier(nom, seuil, gravite, active) ConfigRegle
        +moteur_configure() MoteurRegles
    }

    %% ===== Groupe IA =====
    class DetecteurAnomaliesIA {
        -IsolationForest modele
        +float seuil
        +entrainer(observations) void
        +scores(observations) list~float~
        +anomalies(observations) list~bool~
    }
    class AnalyseIA {
        -DetecteurAnomaliesIA detecteur
        +comparer() ComparaisonReglesIA
        +alertes() list~Alerte~
        +plus_atypiques(nombre) list
    }
    class ServiceIA {
        -DepotAlertes depot_alertes
        +analyser() AnalyseIAVue
        +derniere() AnalyseIAVue
    }

    %% ===== Groupe Statistiques =====
    class StatistiquesVol {
        -list~PositionTrajet~ positions
        +distance_parcourue() float
        +duree_observation() float
        +calculer() StatistiquesVolVue
    }

    %% ===== Groupe Base =====
    class Alerte {
        +str aeronef
        +str nom_regle
        +datetime date_heure
        +float valeur_observee
        +float seuil
        +str message
        +str gravite
    }
    class DepotAlertes {
        -moteur moteur
        +enregistrer(alertes) int
        +lister(regle, statut, gravite, icao24) list~Alerte~
        +changer_statut(id, statut) Alerte
        +existe_deja(Alerte) bool
        +statistiques() Statistiques
    }

    %% ===== Groupe Authentification =====
    class Utilisateur {
        +str email
        -str mot_de_passe_hash
        +str role
        +verifier_mot_de_passe(mdp) bool
        +est_superviseur() bool
    }
    class DepotUtilisateurs {
        -moteur moteur
        +trouver(email) Utilisateur
        +creer(email, mdp, role) Utilisateur
        +lister() list~Utilisateur~
        +changer_role(email, role) Utilisateur
    }

    %% ===== Relations =====
    Aeronef "1" *-- "*" EtatVol : historique
    MoteurRegles "1" o-- "*" Regle : applique
    Regle <|-- R1DelaiContact
    Regle <|-- R2PositionAncienne
    Regle <|-- R3VariationAltitude
    Regle <|-- R4VariationVitesse
    Regle <|-- R5ChangementCap
    Regle ..> Aeronef : évalue
    Regle ..> Alerte : génère
    MoteurRegles ..> Alerte : génère
    CollecteurOpenSky ..> Aeronef : crée
    CollecteurOpenSky ..> EtatVol : crée
    DepotAlertes ..> Alerte : persiste
    DepotRegles ..> MoteurRegles : configure
    AnalyseIA "1" o-- "1" DetecteurAnomaliesIA : utilise
    AnalyseIA ..> Alerte : génère
    ServiceIA ..> AnalyseIA : lance
    ServiceIA ..> DepotAlertes : enregistre
    DepotUtilisateurs ..> Utilisateur : crée
```

## Les seuils des règles (R1 à R5)

Unités conformes aux données OpenSky (m/s). Ce sont les valeurs de départ : le superviseur peut modifier chaque seuil et chaque gravité, ou désactiver une règle, depuis la page « Règles ». Les règles ne s'appliquent qu'aux aéronefs en vol.

| Règle | Classe | Seuil de départ | Gravité de départ | Donnée utilisée |
|---|---|---|---|---|
| R1 | `R1DelaiContact` | dernier contact > 5 min | critical | `last_contact` |
| R2 | `R2PositionAncienne` | position > 10 min | warning | `time_position` |
| R3 | `R3VariationAltitude` | > 15 m/s (vertical) | critical | `taux_vertical` |
| R4 | `R4VariationVitesse` | > 51 m/s en < 60 s | critical | `vitesse` |
| R5 | `R5ChangementCap` | > 45° en < 60 s | warning | `cap` |

## Légende des symboles UML

**Visibilité** (devant un attribut ou une méthode) :

| Symbole | Visibilité | Qui y accède |
|---|---|---|
| `+` | public | tout le monde (l'interface de la classe) |
| `-` | privé | uniquement l'intérieur de la classe |
| `#` | protégé | la classe **et** ses sous-classes |

**Relations** (les traits entre classes) :

| Symbole | Relation | Lecture |
|---|---|---|
| `<\|--` | Héritage | `R1DelaiContact` **est une** `Regle` |
| `*--` | Composition | un `EtatVol` **n'existe pas sans** son `Aeronef` |
| `o--` | Agrégation | le `MoteurRegles` **contient** des `Regle` (qui existent indépendamment) |
| `..>` | Dépendance | une classe **utilise/crée** une autre ponctuellement |
| `<<abstract>>` | Classe abstraite | `Regle` ne s'instancie pas seule : on crée R1…R5 |

## Choix de conception

- **`EtatVol` séparé de `Aeronef`** : un aéronef garde un *historique* d'instantanés (privé, alimenté par `ajouter_etat()`). Indispensable pour R3/R4/R5 qui comparent les valeurs **dans le temps** (variation sur moins de 60 s). `last_contact` sert à R1, `time_position` à R2.
- **`Regle` abstraite + 5 sous-classes** : chaque règle a sa propre logique dans `evaluer()`, mais toutes partagent la même interface. `nom`, `seuil`, `gravite` et `active` sont **protégés (`#`)** car hérités par R1…R5, et ne se modifient que par `modifier_seuil()`, `modifier_gravite()` et `activer()`. Le `MoteurRegles` applique les règles sans connaître leur détail → facile d'en ajouter une 6e.
- **`DepotRegles`** : les réglages du superviseur sont en base (table `rule`), pas dans le code. À chaque collecte, `moteur_configure()` rend un `MoteurRegles` aux réglages en vigueur : un seuil modifié s'applique sans redémarrer.
- **Encapsulation** : les données internes sont **privées (`-`)** et manipulées via des méthodes **publiques (`+`)** — ex. `MoteurRegles._regles` n'est modifiable que par `ajouter_regle()`. `EtatVol` et `Alerte` restent publics car ce sont de simples conteneurs de données.
- **`DepotAlertes` isolé** : la persistance PostgreSQL est séparée du métier. `existe_deja()` évite les doublons d'alertes ; `changer_statut()` fait passer une alerte de « en cours » à « traitée », sans jamais la supprimer.
- **L'IA produit des `Alerte` comme les règles** : `AnalyseIA.alertes()` rend des objets `Alerte` de code « IA ». `ServiceIA` les confie au même `DepotAlertes` : filtres, statut et affichage fonctionnent sans code particulier pour l'IA.
- **`Utilisateur`** : `mot_de_passe_hash` est **privé**, vérifié via `verifier_mot_de_passe()`. L'adresse e-mail sert d'identifiant ; le rôle (utilisateur ou superviseur) décide des pages et des routes accessibles.
- **Une classe par responsabilité côté API** : chaque domaine a sa classe de routes (`ApiAeronefs`, `ApiAlertes`, `ApiRegles`, `ApiIA`, `ApiComptes`, `ApiSante`), assemblées par `ApplicationAeroSafe`. Les routes ne contiennent pas de logique métier : elles délèguent aux dépôts et aux services.
