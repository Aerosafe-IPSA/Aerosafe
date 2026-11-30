# Sprint 7 — Version 1.0 (23 → 29 novembre 2026)

## Planning (23 novembre 2026)

**Objectif du sprint** : le 29 novembre, l'application détecte les anomalies R1 à R5, enregistre les alertes, les affiche au superviseur connecté, et démarre avec `docker compose up`. C'est la version 1.0, rendue le 1er décembre.

Il reste huit jours avant le rendu. Seules les stories Must sont engagées.

| Story | Responsable | Points | État de départ |
|---|---|---|---|
| #18 Connexion avec un rôle | Ryan | 5 | PR #58 à rebrancher sur la base commune |
| #21 Règles R3, R4 et R5 | Ryan | 3 | À faire |
| #22 Enregistrer les alertes | Ryan | 3 | À faire |
| #27 Page d'un avion avec la carte | Teddy | 5 | À faire |
| #28 Dashboard superviseur | Teddy | 5 | PR #62 à brancher sur l'API |
| #17 Données de secours pour la démo | Tov | 2 | À faire |
| #31 Tout lancer avec docker compose up | Tov | 3 | À faire |
| #33 Version 1.0 et rendu du 1er décembre | Lucas | 1 | Préparée, à faire le 30 nov. |

**Capacité engagée** : 27 points.

**Ordre de travail** : #18, #21 et #22 d'abord, car les pages #27 et #28 en dépendent pour afficher des données réelles et des alertes.

**Décisions du Product Owner**

- Les stories Should (#29 seuils, #30 filtres, #32 documentation en ligne) et le bonus #36 (gravité) ne sont pas engagés. Ils ne seront repris que si toutes les stories Must sont fusionnées avant le 27 novembre. C'est la règle fixée dans la méthode : en cas de retard, les Could puis les Should sont abandonnés, jamais la date.
- Le bonus #37 (détection par IA) est déjà prêt ; il sera publié le 25 novembre sans prendre de temps sur le reste.
- Les pages de connexion et de recherche (#25, #26) seront branchées sur l'API dans le cadre de #18 et #27.
- La présentation (#34) et la répétition de la démo (#35) passent au sprint 8 (30 novembre → 6 décembre).

## Daily

Voir la discussion GitHub « Daily – Sprint 7 ».

## Revue (30 novembre 2026)

| Story | Points | État | Trace |
|---|---|---|---|
| #18 Connexion avec un rôle | 5 | Livrée le 26 nov. | PR #58 |
| #21 Règles R3, R4 et R5 | 3 | Livrée le 26 nov. | PR #69, qui remplace la #64 (fermée : elle contenait des fichiers de travail) |
| #22 Enregistrer les alertes | 3 | Livrée le 26 nov., reprise par Lucas | PR #70 (routes) et #71 (enregistrement) |
| #27 Page d'un avion avec la carte | 5 | Livrée le 26 nov. | PR #65 |
| #17 Données de secours pour la démo | 2 | Livrée le 26 nov. | PR #66 |
| #31 Tout lancer avec docker compose up | 3 | Livrée après la date de fin | PR #72 |
| #28 Dashboard superviseur | 5 | Livrée après la date de fin, reprise par Lucas | Branche `feat/28-pages-branchees`, qui remplace la PR #62 |
| #33 Version 1.0 et rendu du 1er décembre | 1 | En cours | Release v1.0.0 |
| #37 Détection d'anomalies par IA (bonus, hors engagement) | — | Livrée le 26 nov. | PR #68 |

**Bilan** : 18 points livrés sur 27 à la date de fin (29 novembre), 26 avec #31 et #28, fusionnées juste après ; #33 se termine avec la release. L'essentiel est arrivé le 26 novembre : neuf pull requests fusionnées dans la journée. La suite de tests est passée de 37 à 123 tests pendant le sprint.

**Objectif du sprint** : atteint, juste après la date de fin. L'application détecte les anomalies R1 à R5, enregistre les alertes, les affiche au superviseur connecté et démarre avec `docker compose up`.

**Réserves du Product Owner**

- #27 a été fermée le 26 novembre alors que la fiche n'affichait que son mode démo : elle n'a lu les données réelles qu'avec le branchement des pages sur l'API (#28).
- Les données de secours (#17) sont écrites en fonctions, et non en classe comme le reste du code Python.
- Les règles ne distinguent pas les aéronefs au sol : sur les trois heures de données de secours, 42 % des alertes concernent des avions au sol.
- Les stories Should (#29, #30, #32) et le bonus #36 n'ont pas été commencés, comme annoncé au planning.

## Rétrospective (30 novembre 2026)

**Ce qui a marché**

- Les branches préparées en parallèle (connexion, règles, alertes, interface, données de secours, IA) se sont assemblées le 26 novembre sans aucun conflit de fusion.
- Le code Python de chaque story est arrivé avec ses tests, et toutes les pull requests fusionnées le 26 novembre avaient la CI verte.

**Ce qui a bloqué**

- Les relectures en début de sprint : la PR #58 était prête le 23 novembre et n'a été fusionnée que le 26 ; la PR #63 a attendu trois jours. Tout ce qui dépendait de la connexion a attendu avec elles.
- Des fichiers de travail ont été committés dans la PR #64, qu'il a fallu refaire sur une branche propre.
- La fiche avion a été écrite avant la connexion et les routes d'alertes dont elle dépend : il a fallu la reprendre pour qu'elle lise les données réelles.
- Deux stories ont été reprises par le Product Owner pour tenir la date (#22 et #28), et deux sont arrivées après la fin du sprint (#31 et #28).

**Actions pour le sprint 8**

1. Une pull request ouverte est relue dans les 24 heures ; au-delà, son auteur demande un autre relecteur.
2. Une story n'est fermée que si elle a été montrée avec des données réelles, pas seulement avec un exemple.
3. La démonstration est répétée deux fois avant le 9 décembre, dont une avec les données de secours (#35).
