/* ==========================================================================
   AeroSafe — code partagé par toutes les pages :
   session et rôles, appels à l'API, en-tête, mise en forme des valeurs.
   ========================================================================== */

"use strict";

/** Adresse de l'API (uvicorn backend.main:app). Modifiable sans toucher au code :
 *  localStorage.setItem("aerosafe.api", "http://autre-machine:8000") */
const API = lireStockage(localStorage, "aerosafe.api") || "http://localhost:8000";

const ROLES = {
    utilisateur: { libelle: "Utilisateur", accueil: "recherche.html" },
    superviseur: { libelle: "Superviseur", accueil: "dashboard.html" },
};

const ICONE_AVION =
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 15.5v-2l-8-5V3.2a1.5 1.5 0 0 0-3 0v5.3l-8 5v2l8-2.5v5.2l-2 1.5V21l3.5-1 3.5 1v-1.3l-2-1.5V13z"/></svg>';


// ---------------------------------------------------------------- Stockage
// Le stockage du navigateur peut être bloqué (navigation privée) : on ne plante jamais.

function lireStockage(zone, cle) {
    try { return zone.getItem(cle); } catch { return null; }
}

function ecrireStockage(zone, cle, valeur) {
    try {
        if (valeur === null) zone.removeItem(cle);
        else zone.setItem(cle, valeur);
    } catch { /* stockage indisponible : la session durera le temps de la page */ }
}


// ---------------------------------------------------------------- Session
// La session est gardée dans sessionStorage : elle disparaît à la fermeture de l'onglet.

const CLE_SESSION = "aerosafe.session";

/** @returns {{email: string, role: string, jeton: string|null, demo: boolean} | null} */
function lireSession() {
    try {
        const session = JSON.parse(lireStockage(sessionStorage, CLE_SESSION));
        return session && ROLES[session.role] ? session : null;
    } catch {
        return null;
    }
}

function ouvrirSession(session) {
    ecrireStockage(sessionStorage, CLE_SESSION, JSON.stringify(session));
}

function fermerSession() {
    ecrireStockage(sessionStorage, CLE_SESSION, null);
}

function pageAccueil(role) {
    return (ROLES[role] || ROLES.utilisateur).accueil;
}

/** Lit le rôle et l'e-mail contenus dans un jeton JWT (sans vérifier la signature :
 *  c'est le rôle de l'API, qui refusera de toute façon un jeton falsifié). */
function lireJeton(jeton) {
    try {
        const base64 = jeton.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
        const json = decodeURIComponent(
            atob(base64).split("").map(c => "%" + c.charCodeAt(0).toString(16).padStart(2, "0")).join("")
        );
        const contenu = JSON.parse(json);
        return { email: contenu.sub, role: contenu.role, expiration: contenu.exp };
    } catch {
        return null;
    }
}

/** Redirige vers la connexion s'il n'y a pas de session, ou vers l'accueil du
 *  rôle si la page est réservée à un autre rôle. Renvoie la session sinon. */
function exigerSession(roleExige = null) {
    const session = lireSession();
    if (!session) {
        const suite = encodeURIComponent(location.pathname.split("/").pop() + location.search);
        location.replace("login.html?suite=" + suite);
        return null;
    }
    if (roleExige && session.role !== roleExige) {
        location.replace(pageAccueil(session.role));
        return null;
    }
    return session;
}

function deconnecter(raison = "") {
    fermerSession();
    location.href = "login.html" + (raison ? "?" + raison : "");
}


// ---------------------------------------------------------------- API

class ErreurApi extends Error {
    constructor(message, statut = 0) {
        super(message);
        this.statut = statut;
    }
}

/** Appelle l'API avec le jeton de la session.
 *  @returns la réponse JSON, ou null si la ressource n'existe pas (404). */
async function lireApi(chemin, options = {}) {
    const session = lireSession();
    const entetes = { Accept: "application/json", ...(options.headers || {}) };
    if (session && session.jeton) entetes.Authorization = "Bearer " + session.jeton;

    let reponse;
    try {
        reponse = await fetch(API + chemin, { ...options, headers: entetes });
    } catch {
        throw new ErreurApi(`Impossible de joindre l'API (${API}). Vérifiez qu'elle est lancée.`);
    }

    if (reponse.status === 401 && !chemin.startsWith("/login")) {
        deconnecter("expire");
        throw new ErreurApi("Session expirée", 401);
    }
    if (reponse.status === 404) return null;
    if (!reponse.ok) {
        let detail = "";
        try { detail = (await reponse.json()).detail; } catch { /* corps vide */ }
        throw new ErreurApi(typeof detail === "string" && detail ? detail : "Erreur " + reponse.status, reponse.status);
    }
    return reponse.json();
}

/** Lit une route qui n'existe peut-être pas encore (ex. /alerts) : null si absente ou en erreur. */
async function lireApiOptionnelle(chemin) {
    try {
        return await lireApi(chemin);
    } catch (erreur) {
        if (erreur.statut === 401) throw erreur;
        return null;
    }
}


// ---------------------------------------------------------------- Mise en forme

const FORMAT_NOMBRE = new Intl.NumberFormat("fr-FR");

function nombre(valeur, unite = "", decimales = 0) {
    if (valeur === null || valeur === undefined || Number.isNaN(valeur)) return "—";
    const texte = valeur.toLocaleString("fr-FR", { maximumFractionDigits: decimales });
    return unite ? texte + " " + unite : texte;
}

function dateHeure(texte) {
    if (!texte) return "—";
    return new Date(texte).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
}

function heure(texte) {
    if (!texte) return "—";
    return new Date(texte).toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
}

function ilYa(texte) {
    if (!texte) return "—";
    const secondes = Math.max(0, Math.round((Date.now() - new Date(texte)) / 1000));
    if (secondes < 60) return `il y a ${secondes} s`;
    if (secondes < 3600) return `il y a ${Math.round(secondes / 60)} min`;
    if (secondes < 86400) return `il y a ${Math.round(secondes / 3600)} h`;
    return dateHeure(texte);
}

/** Échappe un texte venant de l'API avant de l'insérer dans du HTML. */
function echapper(texte) {
    return String(texte ?? "—")
        .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

function lienFiche(icao24, texte) {
    return `<a class="lien" href="fiche-avion.html?icao24=${encodeURIComponent(icao24)}">${echapper(texte || icao24)}</a>`;
}

function classeStatut(statut) {
    if (statut === "En vol") return "vol";
    if (statut === "Contact perdu") return "alerte";
    return "";
}

function etiquetteStatut(statut) {
    return `<span class="etiquette statut ${classeStatut(statut)}">${echapper(statut)}</span>`;
}

/** Cellule « Aéronef » : pastille colorée, indicatif cliquable et code ICAO24 dessous. */
function celluleAeronef(icao24, callsign, statut, enAlerte = false) {
    let classe = "vol";
    if (enAlerte || statut === "Contact perdu") classe = "alerte";
    else if (statut === "Au sol") classe = "sol";
    return `<div class="aeronef">
        <span class="pastille ${classe}">${ICONE_AVION}</span>
        <span>${lienFiche(icao24, callsign || "Sans indicatif")}<span class="code">${echapper(icao24)}</span></span>
    </div>`;
}

/** Flèche ronde de fin de ligne vers la fiche d'un aéronef. */
function flecheFiche(icao24, nom) {
    return `<a class="fleche" href="fiche-avion.html?icao24=${encodeURIComponent(icao24)}" aria-label="Voir la fiche de ${echapper(nom || icao24)}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
    </a>`;
}

const ICONES_VIDE = {
    recherche: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
    ok: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>',
    info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
};

/** Ligne unique d'un tableau vide, avec une icône (recherche, ok ou info). */
function ligneVide(colonnes, titre, texte = "", icone = "info") {
    return `<tr><td colspan="${colonnes}"><div class="etat-vide">
        <span class="icone ${icone === "ok" ? "ok" : ""}">${ICONES_VIDE[icone]}</span>
        <strong>${titre}</strong>${texte}
    </div></td></tr>`;
}

function alertesEnCours(alertes) {
    return (alertes || []).filter(alerte => alerte.statut === "en cours");
}

function pluriel(n, singulier, plurielTexte = singulier + "s") {
    return `${FORMAT_NOMBRE.format(n)} ${n > 1 ? plurielTexte : singulier}`;
}


// ---------------------------------------------------------------- Mise en page

/** Insère l'en-tête commun (logo, menu selon le rôle, compte, déconnexion). */
function afficherEntete(session, pageActive) {
    const pages = [
        { fichier: "dashboard.html", libelle: "Dashboard", role: "superviseur" },
        { fichier: "recherche.html", libelle: "Recherche" },
    ].filter(page => !page.role || page.role === session.role);

    const nav = pages.map(page =>
        `<a href="${page.fichier}" ${page.fichier === pageActive ? 'aria-current="page"' : ""}>${page.libelle}</a>`
    ).join("");

    document.body.insertAdjacentHTML("afterbegin", `
        <header class="entete">
            <a class="marque" href="${pageAccueil(session.role)}">${ICONE_AVION}AeroSafe</a>
            <nav class="nav" aria-label="Navigation principale">${nav}</nav>
            <div class="compte">
                <span class="masquable" id="horloge"></span>
                <b class="masquable">${echapper(session.email)}</b>
                ${session.demo ? '<span class="badge-role badge-demo" title="Données fictives">Démo</span>' : ""}
                <span class="badge-role">${ROLES[session.role].libelle}</span>
                <button class="bouton-texte" type="button" id="deconnexion">Déconnexion</button>
            </div>
        </header>`);

    document.getElementById("deconnexion").addEventListener("click", () => deconnecter());

    // Décor du bandeau bleu (routes aériennes et radar), identique sur toutes les pages
    const hero = document.querySelector(".hero");
    if (hero) hero.insertAdjacentHTML("afterbegin", `
        <svg class="hero-deco" viewBox="0 0 1200 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
            <circle cx="1040" cy="60" r="70"/><circle cx="1040" cy="60" r="140"/><circle cx="1040" cy="60" r="210"/>
            <path d="M-20 260 C 260 180, 520 260, 760 150 S 1100 40, 1240 10"/>
            <path d="M 80 -10 C 220 120, 360 140, 560 190 S 900 300, 1020 330"/>
            <path class="avion" transform="translate(752 140) rotate(70) scale(1.1)" d="M21 15.5v-2l-8-5V3.2a1.5 1.5 0 0 0-3 0v5.3l-8 5v2l8-2.5v5.2l-2 1.5V21l3.5-1 3.5 1v-1.3l-2-1.5V13z"/>
        </svg>`);

    const horloge = document.getElementById("horloge");
    const majHorloge = () => {
        const maintenant = new Date();
        horloge.textContent = maintenant.toLocaleDateString("fr-FR") + " · " +
            maintenant.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
    };
    majHorloge();
    setInterval(majHorloge, 15000);

    document.body.insertAdjacentHTML("beforeend", `
        <footer class="pied">
            <span>AeroSafe · Surveillance des données aéronautiques OpenSky</span>
            <span>${session.demo ? "Mode démo : données fictives" : "API : " + echapper(API)}</span>
        </footer>`);
}

/** Affiche un bandeau (type : "", "erreur" ou "info") dans la zone donnée. */
function afficherBandeau(zone, html, type = "") {
    zone.className = "bandeau " + type;
    zone.innerHTML = html;
    zone.hidden = false;
}


// ---------------------------------------------------------------- Carte Leaflet

const COULEURS = { normal: "#12355b", sol: "#7b8794", alerte: "#c0342b" };

function creerCarte(idElement) {
    // Sans zoom à la molette, faire défiler la page ne dézoome pas la carte (boutons + et − conservés)
    const carte = L.map(idElement, { scrollWheelZoom: false });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        maxZoom: 19,
        className: "fond-carte",
    }).addTo(carte);
    return carte;
}

/** Icône d'avion orientée selon le cap, pour un marqueur Leaflet. */
function iconeAvion(cap, couleur, taille = 22) {
    return L.divIcon({
        className: "icone-avion",
        iconSize: [taille, taille],
        iconAnchor: [taille / 2, taille / 2],
        html: `<svg viewBox="0 0 24 24" style="transform: rotate(${cap || 0}deg)">
                   <path fill="${couleur}" stroke="#fff" stroke-width="1"
                         d="M21 15.5v-2l-8-5V3.2a1.5 1.5 0 0 0-3 0v5.3l-8 5v2l8-2.5v5.2l-2 1.5V21l3.5-1 3.5 1v-1.3l-2-1.5V13z"/>
               </svg>`,
    });
}
