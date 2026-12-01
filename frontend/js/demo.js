/* ==========================================================================
   AeroSafe — données fictives du mode démo.
   Elles reprennent celles des maquettes et restent cohérentes d'une page à
   l'autre : l'alerte R3 d'AFR1462 est la même sur le dashboard, dans la
   recherche et sur la fiche.
   ========================================================================== */

"use strict";

const Demo = (() => {
    const maintenant = Date.now();
    const ilYaSecondes = s => new Date(maintenant - s * 1000).toISOString();

    // icao24, indicatif, pays, statut, latitude, longitude, altitude (m), vitesse (m/s), cap (°), dernier contact (s)
    const LIGNES = [
        ["39bd24", "AFR1462", "France", "En vol", 44.05, -0.53, 9144, 228, 205, 8],
        ["3946e2", "AFR1095", "France", "Contact perdu", 46.1, 3.9, 10058, 236, 160, 420],
        ["39a4c7", "AFR7510", "France", "En vol", 47.6, 1.2, 11277, 241, 35, 15],
        ["398b1f", "AFR6204", "France", "Au sol", 49.01, 2.55, null, 0, 90, 31],
        ["4ca7b5", "RYR8GH", "Irlande", "En vol", 47.4, -1.9, 10970, 230, 110, 6],
        ["3c6444", "DLH95C", "Allemagne", "En vol", 48.3, 6.9, 11580, 247, 250, 4],
        ["400f1a", "BAW304", "Royaume-Uni", "En vol", 49.8, 1.3, 9800, 220, 160, 12],
        ["4b1806", "SWR88V", "Suisse", "En vol", 46.3, 6.4, 7600, 190, 15, 9],
        ["39856a", "TVF31JQ", "France", "En vol", 43.6, 1.4, 4200, 150, 340, 3],
        ["3c4b26", "EWG7HK", "Allemagne", "En vol", 45.2, 5.6, 11880, 239, 200, 11],
        ["4ca2d1", "EIN52A", "Irlande", "En vol", 48.4, -3.8, 11280, 245, 100, 7],
        ["3949e5", "AFR34XP", "France", "En vol", 45.8, 0.9, 10360, 232, 330, 5],
        ["440193", "EZY45TP", "Autriche", "En vol", 44.3, 4.3, 8840, 214, 20, 10],
        ["3443d7", "IBE3471", "Espagne", "En vol", 43.1, -1.2, 10670, 236, 30, 14],
        ["3964a2", "HOP12BD", "France", "Au sol", 47.15, -1.6, null, 0, 210, 44],
        ["4951c4", "TAP1263", "Portugal", "En vol", 46.9, -2.8, 11000, 240, 45, 6],
    ];

    const avions = LIGNES.map(([icao24, callsign, pays, statut, lat, lon, alt, vit, cap, contact]) => ({
        icao24,
        callsign,
        pays_origine: pays,
        statut,
        altitude: alt,
        latitude: lat,
        longitude: lon,
        vitesse: vit,
        cap,
        dernier_contact: ilYaSecondes(contact),
        derniere_observation: ilYaSecondes(contact),
    }));

    const alertes = [
        { aeronef: "3946e2", nom_regle: "R1", date_heure: ilYaSecondes(120), message: "Délai trop long depuis le dernier contact", valeur_observee: 312, seuil: 300, unite: "s", statut: "en cours" },
        { aeronef: "39bd24", nom_regle: "R3", date_heure: ilYaSecondes(180), message: "Variation importante d'altitude", valeur_observee: 18.4, seuil: 15, unite: "m/s", statut: "en cours" },
        { aeronef: "4ca7b5", nom_regle: "R5", date_heure: ilYaSecondes(480), message: "Changement important de direction", valeur_observee: 62, seuil: 45, unite: "°", statut: "en cours" },
        { aeronef: "3c6444", nom_regle: "R4", date_heure: ilYaSecondes(840), message: "Variation importante de vitesse", valeur_observee: 58, seuil: 51, unite: "m/s", statut: "en cours" },
        { aeronef: "400f1a", nom_regle: "R2", date_heure: ilYaSecondes(1020), message: "Position devenue trop ancienne", valeur_observee: 635, seuil: 600, unite: "s", statut: "en cours" },
        { aeronef: "39a4c7", nom_regle: "R3", date_heure: ilYaSecondes(5400), message: "Variation importante d'altitude", valeur_observee: 16.1, seuil: 15, unite: "m/s", statut: "traitée" },
    ];

    function trouver(icao24) {
        return avions.find(avion => avion.icao24 === icao24.toLowerCase()) || null;
    }

    /** Résultats de recherche, au format de GET /aircraft?q=... */
    function rechercher(texte, limite = 50) {
        const q = texte.trim().toLowerCase();
        return avions
            .filter(a => !q || a.icao24.includes(q) || (a.callsign || "").toLowerCase().includes(q))
            .slice(0, limite);
    }

    /** Trajet des 30 dernières minutes, reconstitué en remontant le cap depuis la position actuelle. */
    function trajet(icao24) {
        const avion = trouver(icao24);
        if (!avion) return null;

        const points = [];
        const auSol = avion.statut === "Au sol";
        let { latitude, longitude, cap } = avion;
        const fin = new Date(avion.dernier_contact).getTime();

        for (let i = 0; i <= 30; i++) {
            const virage = Math.sin(i / 5) * 8;
            const altitude = auSol ? null : (avion.altitude || 0) + Math.sin(i / 4) * 140 + (icao24 === "39bd24" && i === 3 ? -560 : 0);
            points.push({
                horodatage: new Date(fin - i * 60 * 1000).toISOString(),
                latitude,
                longitude,
                altitude,
                vitesse: auSol ? 0 : avion.vitesse + Math.sin(i / 3) * 6,
                cap: (cap + virage + 360) % 360,
                taux_vertical: icao24 === "39bd24" && i === 3 ? -18.4 : Math.round(Math.cos(i / 4) * 20) / 10,
                au_sol: auSol,
            });
            if (!auSol) {
                // On recule d'une minute le long du cap (≈ 0,12° par minute à 230 m/s)
                const rad = ((cap + virage) * Math.PI) / 180;
                latitude -= Math.cos(rad) * 0.12;
                longitude -= (Math.sin(rad) * 0.12) / Math.cos((latitude * Math.PI) / 180);
            }
        }
        return points.reverse();
    }

    /** Fiche d'un avion, au format de GET /aircraft/{icao24} */
    function fiche(icao24) {
        const avion = trouver(icao24);
        if (!avion) return null;
        const positions = trajet(icao24);
        return {
            ...avion,
            premiere_observation: positions[0].horodatage,
            nombre_positions: positions.length,
            derniere_position: positions[positions.length - 1],
        };
    }

    function alertesAvion(icao24) {
        return alertes.filter(alerte => alerte.aeronef === icao24.toLowerCase());
    }

    return { avions, alertes, rechercher, fiche, trajet, alertesAvion };
})();
