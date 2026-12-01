"""Service des pages de l'interface web, sans version périmée dans le navigateur."""

from __future__ import annotations

from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope


class PagesInterface(StaticFiles):
    """Sert les fichiers du dossier ``frontend`` en les faisant toujours revérifier.

    Sans consigne, un navigateur garde plusieurs heures sa copie d'une page ou
    de ``api.js`` : après une mise à jour, il continue d'utiliser l'ancienne
    version. L'en-tête ``Cache-Control: no-cache`` l'oblige à demander au
    serveur si le fichier a changé ; s'il n'a pas changé, le serveur répond
    « 304 » et le fichier n'est pas retransmis.
    """

    async def get_response(self, path: str, scope: Scope) -> Response:
        """Renvoie le fichier demandé, avec la consigne de toujours le revérifier."""
        reponse = await super().get_response(path, scope)
        reponse.headers["Cache-Control"] = "no-cache"
        return reponse
