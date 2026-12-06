\# Démonstration de la soutenance (10 minutes)



Application montrée : AeroSafe v1.2.0, lancée avec Docker, avec des données OpenSky en direct.



\## Avant de commencer (la veille, puis 15 minutes avant)



\- \[ ] Docker Desktop est lancé.

\- \[ ] `docker compose up -d`, puis `docker compose ps` : `db` et `api` sont `healthy`, `collector` est `running`.

\- \[ ] `docker compose logs collector --tail 5` : la dernière collecte date de moins de 2 minutes.

\- \[ ] http://localhost:8000/ s'ouvre sur la page de connexion.

\- \[ ] Le seuil de la règle R3 est à 15 m/s (page Règles).

\- \[ ] Deux onglets prêts : l'application et le terminal.



Comptes de démonstration :



| Rôle | Adresse | Mot de passe |

|---|---|---|

| Utilisateur | `utilisateur@aerosafe.fr` | `Utilisateur-2026` |

| Superviseur | `superviseur@aerosafe.fr` | `Superviseur-2026` |



\## Déroulé



| Temps | Écran | Ce qu'on montre | Ce qu'on dit |

|---|---|---|---|

| 0:00 | Terminal | `docker compose ps` | Une commande démarre la base, l'API et le collecteur. Le collecteur lit OpenSky toutes les minutes. |

| 1:00 | Connexion | Compte \*\*utilisateur\*\* | Deux rôles : l'utilisateur consulte, le superviseur pilote. |

| 1:30 | Recherche | La carte, le filtre « En vol », la recherche d'un indicatif | Les avions sont mis à jour chaque minute. |

| 3:00 | Fiche avion | Le trajet, le point rouge d'alerte, les courbes, les statistiques | Chaque alerte se voit sur le trajet, avec son explication. |

| 4:30 | Déconnexion, puis connexion \*\*superviseur\*\* | Le menu change (Tableau de bord, Alertes, Règles, Comptes) | L'utilisateur n'a pas accès à ces pages. |

| 5:00 | Tableau de bord | Les 4 chiffres, les alertes par règle, la carte | Cinq règles surveillent perte de contact, position ancienne, altitude, vitesse et cap. |

| 6:00 | Alertes | Filtre R3 + Critique, puis « Marquer traitée » sur une alerte | Une alerte n'est jamais supprimée : elle passe de « en cours » à « traitée ». |

| 7:00 | Règles | Seuil R3 de 15 à 20, « Enregistrer » | Le réglage s'applique à la collecte suivante, sans redémarrer. Remettre 15 ensuite. |

| 8:00 | Tableau de bord | « Lancer l'analyse » (IA) | Le modèle Isolation Forest repère les vols atypiques, même sans règle déclenchée. |

| 9:15 | Comptes | La liste, « Nommer superviseur » (sans cliquer) | Un superviseur peut en nommer un autre. |

| 9:40 | — | Conclusion | Toutes les exigences BF-01 à BF-11 sont livrées en v1.2.0. |



\## Plan B : OpenSky ne répond pas



Le collecteur n'a plus de nouvelles positions, mais la base garde l'historique : l'application reste utilisable. On le dit au jury, on montre les données déjà là et on continue le déroulé.



Si la base est vide ou cassée, on recharge les données de secours (environ 3 heures de positions réelles) :



```bash

docker compose exec api python -m collector.donnees\_demo charger

docker compose exec api python -m collector.rejeu

```

Cela prend environ 1 minute (41 s pour le chargement, 8 s pour les règles, mesurées le 06/12/2026). Si la base était vide, relancer ensuite l'API pour recréer les comptes de démonstration :

```bash

docker compose restart api

```



Les positions et les alertes déjà présentes sont ignorées : on peut relancer sans doublon.



Si Docker ne démarre pas du tout : lancer `docker compose up -d db`, puis `uvicorn backend.main:app` à la main (voir le README).



\## Répétitions



| Répétition | Date | Durée | Ce qui a coincé |

|---|---|---|---|

| 1 | | | |

| 2 | | | |

