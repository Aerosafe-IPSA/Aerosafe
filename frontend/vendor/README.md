# Bibliothèques de l'interface

Copies locales, servies par l'application : les pages ne dépendent d'aucun site extérieur pour s'afficher (seules les tuiles de la carte viennent d'OpenStreetMap).

| Dossier | Bibliothèque | Version | Licence |
|---|---|---|---|
| `leaflet/` | [Leaflet](https://leafletjs.com) : les cartes | 1.9.4 | BSD 2-Clause (`leaflet/LICENSE`) |
| `chart/` | [Chart.js](https://www.chartjs.org) : les courbes de la fiche | 4.4.1 | MIT (`chart/LICENSE.md`) |

Seule la dernière ligne (`sourceMappingURL`) en a été retirée. Les images de Leaflet (icône de marqueur, bouton des calques) ne sont pas copiées : les pages dessinent leurs points avec `L.circleMarker`, qui n'en a pas besoin. Pour changer de version, remplacer les fichiers par ceux du paquet npm correspondant (`dist/`).
