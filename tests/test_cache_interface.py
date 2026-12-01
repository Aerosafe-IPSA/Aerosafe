"""Tests du cache des pages : le navigateur doit toujours revérifier les fichiers."""

import pytest
from fastapi.testclient import TestClient

from backend.application import ApplicationAeroSafe
from backend.bdd import BaseDeDonnees


@pytest.fixture(scope="module")
def client():
    """API branchée sur une base de test vide."""
    return TestClient(ApplicationAeroSafe(BaseDeDonnees("sqlite://")).app)


@pytest.mark.parametrize(
    "fichier", ["api.js", "login.html", "inscription.html", "connexion.css"]
)
def test_les_fichiers_de_l_interface_sont_toujours_reverifies(client, fichier):
    reponse = client.get(f"/app/{fichier}")

    assert reponse.status_code == 200
    assert reponse.headers["cache-control"] == "no-cache"


def test_un_fichier_inchange_n_est_pas_retransmis(client):
    premiere = client.get("/app/api.js")

    seconde = client.get(
        "/app/api.js", headers={"If-None-Match": premiere.headers["etag"]}
    )

    assert seconde.status_code == 304
    assert seconde.headers["cache-control"] == "no-cache"
