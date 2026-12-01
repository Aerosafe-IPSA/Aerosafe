"""Tests des pages de l'interface : servies par l'API et branchées sur ClientApi."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees

PAGES_PUBLIQUES = ["login.html", "inscription.html"]
PAGES_CONNECTEES = ["recherche.html", "fiche-avion.html"]
PAGES_SUPERVISEUR = ["dashboard.html", "alertes.html", "regles.html", "comptes.html"]
PAGES_APPLICATION = PAGES_CONNECTEES + PAGES_SUPERVISEUR
PAGES = PAGES_PUBLIQUES + PAGES_APPLICATION


@pytest.fixture(scope="module")
def client():
    """API branchée sur une base de test vide."""
    return TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)


@pytest.mark.parametrize("page", PAGES)
def test_page_servie_et_branchee_sur_le_client_de_l_api(client, page):
    reponse = client.get(f"/app/{page}")

    assert reponse.status_code == 200
    assert '<script src="api.js?v=1.2.0"></script>' in reponse.text
    assert "new ClientApi()" in reponse.text


@pytest.mark.parametrize("page", PAGES)
def test_aucun_mot_de_passe_ni_adresse_d_api_dans_la_page(client, page):
    contenu = client.get(f"/app/{page}").text

    assert "admin123" not in contenu
    assert "chercheur123" not in contenu
    assert "localhost:8000" not in contenu


def test_la_connexion_passe_par_le_serveur(client):
    contenu = client.get("/app/login.html").text

    assert "api.connecter(" in contenu


@pytest.mark.parametrize("page", PAGES_APPLICATION)
def test_les_pages_de_l_application_partagent_style_et_bandeau(client, page):
    contenu = client.get(f"/app/{page}").text

    assert '<link rel="stylesheet" href="aerosafe.css?v=1.2.0">' in contenu
    assert '<script src="interface.js?v=1.2.0"></script>' in contenu
    assert "new PageAeroSafe(this.api, " in contenu


@pytest.mark.parametrize("page", PAGES_SUPERVISEUR)
def test_les_pages_du_superviseur_exigent_son_role(client, page):
    nom = page.removesuffix(".html")

    assert (
        f'new PageAeroSafe(this.api, "{nom}", "superviseur")'
        in client.get(f"/app/{page}").text
    )


def test_le_bandeau_verifie_la_connexion_et_reserve_des_pages_au_superviseur(client):
    contenu = client.get("/app/interface.js").text

    assert "this.api.exigerConnexion(this.roleExige)" in contenu
    for page in ("alertes.html", "regles.html", "comptes.html", "dashboard.html"):
        assert f'adresse: "{page}", superviseur: true' in contenu
    assert 'adresse: "recherche.html", superviseur: false' in contenu
    assert "fiche-avion.html?icao24=" in contenu


@pytest.mark.parametrize("page", PAGES)
def test_aucune_page_ne_depend_d_un_site_exterieur_pour_ses_scripts(client, page):
    contenu = client.get(f"/app/{page}").text

    assert 'src="http' not in contenu
    assert 'href="http' not in contenu


@pytest.mark.parametrize(
    "fichier",
    [
        "aerosafe.css",
        "interface.js",
        "vendor/leaflet/leaflet.js",
        "vendor/leaflet/leaflet.css",
        "vendor/chart/chart.umd.js",
    ],
)
def test_fichiers_communs_servis(client, fichier):
    assert client.get(f"/app/{fichier}").status_code == 200


def test_les_modifications_passent_par_le_client_de_l_api(client):
    assert (
        'this.api.envoyer("PATCH", "/alerts/"' in client.get("/app/alertes.html").text
    )
    assert 'this.api.envoyer("PATCH", "/rules/"' in client.get("/app/regles.html").text
    assert 'this.api.envoyer("PATCH", "/users/"' in client.get("/app/comptes.html").text
    assert (
        'this.api.envoyer("POST", "/ia/analyse")'
        in client.get("/app/dashboard.html").text
    )


def test_la_recherche_affiche_une_carte_sans_donnee_reservee_au_superviseur(client):
    contenu = client.get("/app/recherche.html").text

    assert 'src="vendor/leaflet/leaflet.js"' in contenu
    assert 'id="map"' in contenu
    for route in ("/alerts", "/stats", "/rules", "/ia", "/users"):
        assert f'"{route}' not in contenu
