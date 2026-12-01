/**
 * Client de l'API AeroSafe, commun à toutes les pages.
 *
 * Il garde le jeton reçu à la connexion et l'envoie avec chaque requête.
 * Exemple : const api = new ClientApi(); const avions = await api.appeler("/aircraft?q=afr");
 */

/** Erreur renvoyée par l'API : son code HTTP et, s'il existe, le détail donné par le serveur. */
class ErreurApi extends Error {
  constructor(statut, chemin, detail) {
    super("Erreur de l'API (" + statut + ") sur " + chemin);
    this.statut = statut;
    this.detail = detail;
  }
}

class ClientApi {
  constructor() {
    this.cleJeton = "aerosafe.jeton";
    this.pageConnexion = "login.html";
  }

  /** Jeton de la personne connectée, ou null. */
  get jeton() {
    return sessionStorage.getItem(this.cleJeton);
  }

  /**
   * Connecte la personne et enregistre son jeton.
   * Renvoie son compte ({email, role}), ou null si les identifiants sont faux.
   */
  async connecter(email, motDePasse) {
    const reponse = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email, mot_de_passe: motDePasse }),
    });
    if (!reponse.ok) {
      return null;
    }
    const donnees = await reponse.json();
    sessionStorage.setItem(this.cleJeton, donnees.access_token);
    return this.appeler("/me");
  }

  /**
   * Crée un compte utilisateur.
   * Renvoie null si le compte est créé, sinon le message à afficher.
   */
  async inscrire(email, motDePasse) {
    const reponse = await fetch("/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email, mot_de_passe: motDePasse }),
    });
    if (reponse.status === 201) {
      return null;
    }
    if (reponse.status === 409) {
      return "Un compte existe déjà pour cette adresse.";
    }
    if (reponse.status === 422) {
      return "Adresse e-mail invalide, ou mot de passe de moins de 8 caractères.";
    }
    return "Le compte n'a pas pu être créé. Réessayez dans un instant.";
  }

  /** Oublie le jeton et revient à la page de connexion. */
  deconnecter() {
    sessionStorage.removeItem(this.cleJeton);
    window.location.href = this.pageConnexion;
  }

  /**
   * Lit une route de l'API et renvoie sa réponse (objet ou liste).
   * Sans jeton valide, renvoie vers la page de connexion.
   * Renvoie null si la ressource n'existe pas (404).
   */
  async appeler(chemin) {
    return this._requete("GET", chemin);
  }

  /**
   * Envoie une modification à l'API (méthode "POST" ou "PATCH") et renvoie sa réponse.
   * Exemple : await api.envoyer("PATCH", "/alerts/12", { statut: "traitée" });
   */
  async envoyer(methode, chemin, corps) {
    return this._requete(methode, chemin, corps);
  }

  async _requete(methode, chemin, corps) {
    if (!this.jeton) {
      this.deconnecter();
      return null;
    }
    const options = {
      method: methode,
      headers: { Authorization: "Bearer " + this.jeton },
    };
    if (corps !== undefined) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(corps);
    }
    const reponse = await fetch(chemin, options);
    if (reponse.status === 401) {
      this.deconnecter();
      return null;
    }
    if (reponse.status === 404) {
      return null;
    }
    if (!reponse.ok) {
      let detail = "";
      try {
        const contenu = await reponse.json();
        detail = typeof contenu.detail === "string" ? contenu.detail : "";
      } catch (erreur) {
        detail = "";
      }
      throw new ErreurApi(reponse.status, chemin, detail);
    }
    return reponse.json();
  }

  /**
   * Vérifie qu'une personne est connectée et renvoie son compte.
   * À appeler au chargement de chaque page protégée. Si un rôle est exigé
   * et que le compte ne l'a pas, renvoie vers la recherche.
   */
  async exigerConnexion(roleExige) {
    const compte = await this.appeler("/me");
    if (compte && roleExige && compte.role !== roleExige) {
      window.location.href = "recherche.html";
      return null;
    }
    return compte;
  }
}
