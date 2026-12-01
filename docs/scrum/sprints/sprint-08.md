# Sprint 8 — Supervision complète et soutenance (30 novembre → 6 décembre 2026)

## Planning

Le périmètre a été arrêté par le Product Owner le 1er décembre, après le rendu de la version 1.0.

**Objectif du sprint** : le 6 décembre, le superviseur règle les règles, traite les alertes et lance l'analyse par IA depuis l'interface, et l'équipe est prête pour la soutenance du 9 décembre (démonstration de 10 minutes, présentation de 20 minutes).

La version 1.0 a été rendue le 1er décembre. Elle couvrait toutes les exigences Must du cahier des charges ; ce sprint reprend les Should et le Could laissés de côté au sprint 7.

| Story | Responsable | Points | Priorité |
|---|---|---|---|
| #29 Modifier les seuils des règles (BF-09) | Ryan | 3 | Should |
| #30 Filtrer et traiter les alertes (BF-08) | Ryan | 3 | Should |
| #36 Niveau de gravité des alertes (BF-10) | Ryan | 2 | Could |
| #34 Présentation PowerPoint | Ryan | 3 | Must |
| #35 Préparer et répéter la démo | Tov | 2 | Must |

**Capacité engagée** : 13 points.

**Décisions du Product Owner**

- #34 et #35 passent avant tout le reste : la soutenance est notée sur la démonstration et la présentation.
- Les routes ne suffisent pas : une exigence n'est livrée que si le superviseur peut s'en servir depuis l'interface. Quatre stories ont donc été ajoutées au backlog le 1er décembre, sans estimation en équipe : l'analyse par IA lancée depuis l'application (#83), les statistiques de vol et la gestion des comptes (#85), l'interface commune avec les pages Alertes, Règles et Comptes (#87), et la version 1.2.
- Les données de secours sont réécrites en classe, réserve notée à la revue du sprint 7.
- #32 (documentation du code en ligne, Should, 2 points) n'est pas engagée : elle ne sera reprise que si tout le reste est fusionné.

## Daily

Discussion GitHub « Daily – Sprint 8 », à ouvrir par le Scrum Master.

## Avancement au 1er décembre 2026

| Story | État | Trace |
|---|---|---|
| #29 Modifier les seuils des règles | Livrée le 1er déc. | PR #82, qui reprend sur le `main` actuel le travail de Ryan des PR #76, #78 et #79 (fermées : elles partaient d'une branche du 20 novembre) |
| #30 Filtrer et traiter les alertes | Livrée le 1er déc. | PR #82 |
| #36 Niveau de gravité des alertes | Livrée le 1er déc. | PR #82 |
| #83 Analyse par IA depuis l'application (BF-11) | Livrée le 1er déc. | PR #84 |
| #85 Statistiques de vol et gestion des comptes | Livrée le 1er déc. | PR #86 |
| #87 Interface commune, pages Alertes, Règles et Comptes | Livrée le 1er déc. | PR #88 |
| Version 1.2 | Publiée | Branche `chore/version-1.2` |
| #34 Présentation PowerPoint | À faire | — |
| #35 Préparer et répéter la démo | À faire | — |
| #32 Documentation du code en ligne | Non engagée | — |

Avec la version 1.2, toutes les exigences fonctionnelles du cahier des charges V3 sont livrées, de BF-01 à BF-11. La suite de tests est passée de 141 à 205 tests.

**Réserve** : les PR #82, #84, #86 et #88 ont été fusionnées par le Product Owner dans les minutes qui ont suivi leur ouverture, sans attendre la relecture d'un coéquipier. Elles restent à relire avant la soutenance.

## Revue (6 décembre 2026)

À remplir à la revue.

## Rétrospective (6 décembre 2026)

À remplir à la rétrospective.
