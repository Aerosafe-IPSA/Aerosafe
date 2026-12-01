/**
 * Éléments communs aux pages de l'application : mise en forme des valeurs,
 * étiquettes de statut et bandeau de navigation.
 *
 * Tout texte venu de l'API est placé dans la page avec textContent : il n'est
 * jamais lu comme du HTML.
 */

/** Met en forme les nombres, les dates et les durées, à la française. */
class Format {
  static nombre(valeur, unite, decimales) {
    if (valeur === null || valeur === undefined) {
      return "—";
    }
    const texte = valeur.toLocaleString("fr-FR", { maximumFractionDigits: decimales || 0 });
    return unite ? texte + " " + unite : texte;
  }

  static dateHeure(texte) {
    if (!texte) {
      return "—";
    }
    return new Date(texte).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
  }

  static heure(texte) {
    return new Date(texte).toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
  }

  static ilYa(texte) {
    if (!texte) {
      return "—";
    }
    const secondes = Math.round((Date.now() - new Date(texte)) / 1000);
    if (secondes < 60) {
      return "il y a " + Math.max(secondes, 0) + " s";
    }
    if (secondes < 3600) {
      return "il y a " + Math.round(secondes / 60) + " min";
    }
    return Format.dateHeure(texte);
  }

  static duree(secondes) {
    if (secondes === null || secondes === undefined) {
      return "—";
    }
    const minutes = Math.round(secondes / 60);
    if (minutes < 60) {
      return minutes + " min";
    }
    return Math.floor(minutes / 60) + " h " + String(minutes % 60).padStart(2, "0");
  }

  static pourcentage(taux) {
    return (taux * 100).toLocaleString("fr-FR", { maximumFractionDigits: 1 }) + " %";
  }
}

/** Fabrique les petites étiquettes : statut d'un avion, règle, gravité, statut d'une alerte. */
class Etiquette {
  static creer(texte, classe) {
    const element = document.createElement("span");
    element.className = classe;
    element.textContent = texte;
    return element;
  }

  static statutAvion(statut) {
    const classes = { "En vol": "vol", "Au sol": "sol", "Contact perdu": "perdu" };
    return Etiquette.creer(statut, "pastille " + (classes[statut] || "inconnu"));
  }

  static regle(code) {
    return Etiquette.creer(code, code === "IA" ? "code ia" : "code");
  }

  static gravite(code) {
    if (code === "critical") {
      return Etiquette.creer("Critique", "gravite critique");
    }
    return Etiquette.creer("Avertissement", "gravite avertissement");
  }

  static statutAlerte(statut) {
    if (statut === "en cours") {
      return Etiquette.creer("En cours", "pastille ouverte");
    }
    return Etiquette.creer("Traitée", "pastille traitee");
  }

  /** Lien vers la fiche d'un avion, affiché par son indicatif ou, à défaut, son code. */
  static lienAvion(icao24, callsign) {
    const lien = document.createElement("a");
    lien.href = "fiche-avion.html?icao24=" + encodeURIComponent(icao24);
    lien.textContent = callsign || icao24;
    return lien;
  }
}

/**
 * Une page de l'application : vérifie la connexion, puis affiche le bandeau
 * avec les pages auxquelles le compte a droit.
 *
 * Exemple : const page = new PageAeroSafe(api, "alertes", "superviseur");
 *           const compte = await page.ouvrir();
 */
class PageAeroSafe {
  constructor(api, pageActive, roleExige) {
    this.api = api;
    this.pageActive = pageActive;
    this.roleExige = roleExige;
    this.liens = [
      { page: "dashboard", texte: "Tableau de bord", adresse: "dashboard.html", superviseur: true },
      { page: "recherche", texte: "Recherche", adresse: "recherche.html", superviseur: false },
      { page: "alertes", texte: "Alertes", adresse: "alertes.html", superviseur: true },
      { page: "regles", texte: "Règles", adresse: "regles.html", superviseur: true },
      { page: "comptes", texte: "Comptes", adresse: "comptes.html", superviseur: true },
    ];
  }

  /** Renvoie le compte connecté, ou null si la personne a été renvoyée ailleurs. */
  async ouvrir() {
    const compte = await this.api.exigerConnexion(this.roleExige);
    if (compte === null) {
      return null;
    }
    this.afficherBandeau(compte);
    return compte;
  }

  /** Construit le bandeau ; sans compte (mode démo), il ne contient que le nom de l'application. */
  afficherBandeau(compte) {
    const bandeau = document.createElement("header");
    bandeau.className = "bandeau";

    const marque = document.createElement("a");
    marque.className = "marque";
    marque.href = "recherche.html";
    marque.innerHTML =
      '<svg viewBox="0 0 26 26" aria-hidden="true">' +
      '<path d="M3 23 C9 20 10 13 15 11 S22 7 23 3" fill="none" stroke="#7fb8ee" stroke-width="2.2" stroke-linecap="round"/>' +
      '<circle cx="15" cy="11" r="3.4" fill="#c0342b" stroke="white" stroke-width="1.4"/></svg>';
    marque.append("AeroSafe");
    bandeau.appendChild(marque);

    if (compte) {
      const superviseur = compte.role === "superviseur";

      const navigation = document.createElement("nav");
      navigation.setAttribute("aria-label", "Pages de l'application");
      this.liens.forEach((lien) => {
        if (lien.superviseur && !superviseur) {
          return;
        }
        const element = document.createElement("a");
        element.href = lien.adresse;
        element.textContent = lien.texte;
        if (lien.page === this.pageActive) {
          element.setAttribute("aria-current", "page");
        }
        navigation.appendChild(element);
      });
      bandeau.appendChild(navigation);

      const zoneCompte = document.createElement("div");
      zoneCompte.className = "compte";
      const adresse = Etiquette.creer(compte.email, "adresse");
      adresse.id = "compte";
      zoneCompte.appendChild(adresse);
      zoneCompte.appendChild(Etiquette.creer(superviseur ? "Superviseur" : "Utilisateur", "role"));
      const bouton = document.createElement("button");
      bouton.type = "button";
      bouton.id = "deconnexion";
      bouton.textContent = "Déconnexion";
      bouton.addEventListener("click", () => this.api.deconnecter());
      zoneCompte.appendChild(bouton);
      bandeau.appendChild(zoneCompte);
    }

    document.body.prepend(bandeau);
  }

  /**
   * Affiche un message dans la zone #annonce de la page.
   * genre : "erreur", "succes" ou rien pour une simple information.
   */
  annoncer(texte, genre) {
    const zone = document.getElementById("annonce");
    zone.textContent = texte;
    zone.className = "annonce" + (genre ? " " + genre : "");
  }

  /** Efface le message affiché par annoncer(). */
  effacerAnnonce() {
    const zone = document.getElementById("annonce");
    zone.textContent = "";
    zone.className = "annonce cache";
  }

  /** Texte à afficher quand un appel à l'API échoue. */
  static messageErreur(erreur) {
    if (erreur instanceof ErreurApi && erreur.detail) {
      return erreur.detail;
    }
    return "L'application n'a pas répondu. Vérifiez qu'elle est lancée, puis rechargez la page.";
  }
}
