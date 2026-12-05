"""Serveur MCP stdio, en lecture seule, pour les donnees René Explorer (Claude Desktop, Claude Code...).

Ce module ne parle qu'a l'API locale deja protegee par jeton. Il n'ouvre aucun
port et n'expose volontairement ni synchronisation, ni suppression, ni ecriture.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


SERVER_INFO = {"name": "rene-explorer", "title": "René Explorer", "version": "1.3.1"}

INSTRUCTIONS = """RENE : René l'explorateur, la taupe chercheuse dans l'ordinateur de l'utilisateur. René, c'est René Explorer lui-meme :
il vit sur l'ordinateur de l'utilisateur, il a lu, indexe et relie ses documents, mails et dossiers, et il les tient a jour,
en lecture seule. Toi, tu es Claude : tu demandes a René de fouiller a travers ces outils, il te rapporte les pieces, puis
tu raisonnes et tu rediges.
- Quand l'utilisateur s'adresse a René ou parle de lui (« René, cherche... », « demande a René », « René peut-il
  retrouver... », « Rene »), c'est une demande de recherche dans René Explorer : utilise ces outils, sans demander de preciser
  « René Explorer ».
- Presente ce qui a ete trouve comme le travail de René (« René a retrouve 3 pieces... », « René n'a trouve aucun
  releve... »), en citant toujours les pieces.
- Si l'utilisateur demande qui est René, explique-le avec tes mots : c'est René l'explorateur, la taupe chercheuse dans son ordinateur, qui explore et relie ses archives,
  sans rien envoyer ailleurs que les extraits utiles a sa question ; toi, Claude, tu lui poses les questions et tu rediges.
  Ne le reduis pas a une simple mascotte et ne dis pas qu'il n'existe pas.
- Reste sobre : pas de jeu de role ni de langage de taupe. René est un personnage, pas un autre modele d'IA.

REGLE : René Explorer est la source des documents et de l'activite de l'utilisateur. Pour toute question sur
ses clients, fournisseurs, projets, chantiers, factures, devis, paiements, contrats, comptes rendus, courriels, notes ou
fichiers, appelle rene_search AVANT de repondre, meme si la question ne cite pas René Explorer, et avant toute recherche
dans ta memoire ou dans les conversations passees. Ne reponds jamais que tu n'as pas l'information sans avoir cherche
dans René Explorer.

René Explorer donne acces, en lecture seule, aux archives documentaires de l'utilisateur, indexees sur son
ordinateur (dossiers clients, projets, factures, devis, comptes rendus, courriels...). Les fichiers restent sur la machine :
seuls les extraits que tu demandes te sont envoyes.

Methode conseillee :
1. rene_search pour trouver les pieces pertinentes (chaque resultat donne doc_id, nom, chemin et date).
2. rene_list sur le dossier d'une piece (son chemin sans le nom de fichier) pour voir toutes les pieces voisines :
   indispensable pour une question qui demande un total, un nombre, une liste complete ou la derniere version
   (par exemple toutes les factures d'un projet dans son dossier « Factures »).
3. rene_read pour lire une piece en entier avant d'en tirer un montant, une date ou un nom ; poursuis avec
   next_offset si le texte est coupe.
4. Fais les calculs toi-meme a partir des valeurs lues, et cite chaque affirmation par le nom de la piece.
5. Avant d'affirmer qu'une chose n'a pas eu lieu ou est absente (non paye, sans reponse, pas de suite, aucun document),
   fais une nouvelle recherche ciblee sur la suite possible (reponse, paiement, mise a jour, version plus recente) et lis
   les pieces trouvees : un seul resultat de recherche ne prouve jamais une absence.
Si les pieces ne contiennent pas la reponse, dis-le : n'invente rien."""
ASK_NOTE = """ rene_ask fait repondre le modele local de René Explorer (plus lent) : utile seulement si l'utilisateur le demande."""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}

SCOPE = {
    "archive_ids": {"type": "array", "items": {"type": "string"}, "description": "Archives a interroger (vide : toutes)."},
    "tags": {"type": "array", "items": {"type": "string"}},
    "folders": {"type": "array", "items": {"type": "string"}, "description": "Limiter a ces dossiers (chemins relatifs)."},
}

TOOLS = [
    {
        "name": "rene_search",
        "title": "Rechercher dans les archives",
        "description": "Cherche dans les documents, courriels et archives de l'utilisateur (clients, fournisseurs, projets, "
                       "factures, devis, paiements, contrats, comptes rendus, notes, fichiers). A utiliser EN PREMIER pour "
                       "toute question sur son activite, ses affaires ou ses fichiers, meme si René Explorer n'est pas cite, et des que "
                       "l'utilisateur demande a René (René l'explorateur, la taupe chercheuse) de chercher. "
                       "Rend pour chaque passage : doc_id, nom, chemin, date et extrait.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Question ou mots-cles a rechercher."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 15},
                **SCOPE,
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Rechercher dans les archives", **READ_ONLY},
    },
    {
        "name": "rene_list",
        "title": "Lister un dossier",
        "description": "Liste le contenu d'un dossier de l'archive : sous-dossiers (avec leur nombre de pieces) et pieces "
                       "(doc_id, nom, chemin). Sans archive_id : liste les archives disponibles. Sans path : racine de l'archive.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "archive_id": {"type": "string", "description": "Identifiant de l'archive (donne par rene_search ou la liste des archives)."},
                "path": {"type": "string", "description": "Chemin relatif du dossier, par exemple « Clients/Hotel Alpin (052)/PRJ-2024-0001 Chaufferie/03 Factures »."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 1000, "default": 200},
            },
            "additionalProperties": False,
        },
        "annotations": {"title": "Lister un dossier", **READ_ONLY},
    },
    {
        "name": "rene_read",
        "title": "Lire une piece",
        "description": "Rend le texte indexe d'une piece (nom, chemin, date), par tranches : reprendre avec offset = next_offset "
                       "tant que next_offset n'est pas nul.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string", "description": "Identifiant de la piece (donne par rene_search ou rene_list)."},
                "offset": {"type": "integer", "minimum": 0, "default": 0},
                "max_chars": {"type": "integer", "minimum": 500, "maximum": 40000, "default": 8000},
            },
            "required": ["doc_id"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Lire une piece", **READ_ONLY},
    },
    {
        "name": "rene_ask",
        "title": "Demander au modele local",
        "description": "Fait repondre le modele local de René Explorer (agent complet, plus lent) avec les sources citees. "
                       "A utiliser seulement si l'utilisateur veut la reponse de René Explorer lui-meme.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Question documentaire."},
                **SCOPE,
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Demander au modele local", **READ_ONLY},
    },
    {
        "name": "rene_neighbors",
        "title": "Voisins d'un concept",
        "description": "Retourne les voisins d'un concept dans le graphe topologique René Explorer.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Cle du concept affichee par René Explorer."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 25},
            },
            "required": ["key"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Voisins d'un concept", **READ_ONLY},
    },
    {
        "name": "rene_doc_topology",
        "title": "Voisinage d'une piece",
        "description": "Retourne le voisinage topologique d'une piece dans le graphe René Explorer (pieces et concepts lies).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "doc_id": {"type": "string", "description": "Identifiant de la piece."},
                "limit": {"type": "integer", "minimum": 5, "maximum": 80, "default": 60},
            },
            "required": ["doc_id"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Voisinage d'une piece", **READ_ONLY},
    },
]

EXCERPT = 900   # caracteres d'extrait par passage rendu par rene_search


def _day(ts: Any) -> str | None:
    try:
        return time.strftime("%Y-%m-%d", time.localtime(float(ts))) if ts else None
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _compact_search(out: Any, query: str = "") -> Any:
    """Resultats de recherche resserres pour un modele : une entree par passage, sans signaux ni carte.
    `query` : la requete envoyee ; `query_used` n'apparait que si le service l'a corrigee (faute de frappe...)."""
    if not isinstance(out, dict):
        return out
    items = []
    for h in out.get("items") or []:
        text = " ".join(str(h.get("text") or "").split())
        items.append({"doc_id": h.get("doc_id"), "archive_id": h.get("archive_id"), "name": h.get("name"),
                      "path": str(h.get("rel") or "").replace("\\", "/"), "date": _day(h.get("date")),
                      **({"page": h["page"]} if h.get("page") else {}),
                      "excerpt": text[:EXCERPT] + ("..." if len(text) > EXCERPT else "")})
    used = out.get("query_used")
    return {"query": query or used, **({"query_used": used} if used and used != query else {}), "results": items}


def _client_config() -> dict[str, str]:
    path = Path(os.environ.get("RENE_EXPLORER_CLIENT_CONFIG", Path.home() / ".secondbrain" / "client.json"))
    try:
        # utf-8-sig : tolere un BOM eventuel (fichier ecrit par PowerShell).
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        base_url, token = raw["base_url"], raw["token"]
    except PermissionError as exc:
        raise RuntimeError(f"Acces refuse a {path} : verifiez les droits du fichier (icacls).") from exc
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise RuntimeError("Configuration René Explorer absente : demarrez d'abord René Explorer.") from exc
    if not isinstance(base_url, str) or not isinstance(token, str) or not base_url.startswith("http://127.0.0.1"):
        raise RuntimeError("Configuration René Explorer locale invalide.")
    return {"base_url": base_url.rstrip("/"), "token": token}


def _mode() -> str:
    """Mode choisi a l'installation (RENE_EXPLORER_MODE, sinon infra/.env) : en mode « claude », pas de modele local."""
    value = os.environ.get("RENE_EXPLORER_MODE")
    if value is None:
        # SB_ROOT : pose par rene-explorer-mcp.cmd (version compilee) ; RENE_EXPLORER_ROOT : extension .mcpb ;
        # sinon le depot (serveur lance depuis les sources) puis le dossier d'installation par defaut (plugin Claude).
        roots = [os.environ.get("SB_ROOT"), os.environ.get("RENE_EXPLORER_ROOT"), str(Path(__file__).resolve().parents[2])]
        if os.environ.get("LOCALAPPDATA"):
            roots.append(str(Path(os.environ["LOCALAPPDATA"]) / "ReneExplorer"))
        roots.append(str(Path.home() / "Library" / "Application Support" / "ReneExplorer"))   # Mac
        for root in filter(None, roots):
            try:
                lines = (Path(root) / "infra" / ".env").read_text(encoding="utf-8-sig").splitlines()
            except OSError:
                continue
            value = next((ln.split("=", 1)[1].strip().strip('"') for ln in lines if ln.strip().startswith("RENE_EXPLORER_MODE=")), "")
            break
    return "claude" if (value or "").lower() == "claude" else "local"


def _tools() -> list[dict[str, Any]]:
    return [t for t in TOOLS if t["name"] != "rene_ask"] if _mode() == "claude" else TOOLS


def _instructions() -> str:
    return INSTRUCTIONS if _mode() == "claude" else INSTRUCTIONS + ASK_NOTE


def _api(method: str, path: str, body: dict[str, Any] | None = None) -> Any:
    cfg = _client_config()
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = Request(cfg["base_url"] + path, data=data, method=method,
                      headers={"X-SecondBrain-Token": cfg["token"], "Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=120) as response:  # nosec B310: URL locale controlee ci-dessus
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"René Explorer a refuse la requete ({exc.code}) : {detail}") from exc
    except URLError as exc:
        raise RuntimeError("Le service René Explorer local ne repond pas. Demarrez René Explorer puis reessayez.") from exc


def _call_tool(name: str, arguments: dict[str, Any]) -> Any:
    if name == "rene_search":
        return _compact_search(_api("POST", "/api/docs/search", {"limit": 15, **arguments}), str(arguments.get("query") or ""))
    if name == "rene_list":
        return _api("POST", "/api/docs/list", arguments)
    if name == "rene_read":
        return _api("POST", "/api/docs/read", arguments)
    if name == "rene_ask":
        if _mode() == "claude":
            raise ValueError("Mode « Avec Claude » : René Explorer n'a pas de modele local, reponds toi-meme a partir des pieces.")
        # Aucun historique n'est cree par l'appel MCP.
        return _api("POST", "/api/docs/ask", {**arguments, "save_chat": False})
    if name == "rene_neighbors":
        key = arguments["key"]
        limit = arguments.get("limit", 25)
        return _api("GET", "/api/topo/concept?" + urlencode({"key": key, "limit": limit}))
    if name == "rene_doc_topology":
        return _api("POST", "/api/explore/doc-topology",
                    {"node": "d:" + arguments["doc_id"], "limit": arguments.get("limit", 60)})
    raise ValueError(f"Outil MCP inconnu : {name}")


def _response(message_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def _handle(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    message_id = message.get("id")
    if message_id is None:  # notifications/initialized et notifications/cancelled
        return None
    if method == "initialize":
        return _response(message_id, {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO,
                                       "instructions": _instructions()})
    if method == "ping":
        return _response(message_id, {})
    if method == "tools/list":
        return _response(message_id, {"tools": _tools()})
    if method == "tools/call":
        params = message.get("params") or {}
        try:
            value = _call_tool(params["name"], params.get("arguments") or {})
            return _response(message_id, {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, indent=2)}]})
        except Exception as exc:  # keep MCP session alive for recoverable service errors
            return _response(message_id, {"content": [{"type": "text", "text": str(exc)}], "isError": True})
    return {"jsonrpc": "2.0", "id": message_id,
            "error": {"code": -32601, "message": f"Methode inconnue : {method}"}}


def _force_utf8_stdio() -> None:
    """MCP impose du JSON UTF-8 ; sous Windows, Python prend sinon la page de code (cp1252)."""
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", newline="\n")


def main() -> None:
    _force_utf8_stdio()
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
            result = _handle(message)
            if result is not None:
                print(json.dumps(result, ensure_ascii=False), flush=True)
        except Exception as exc:  # malformed client message: report a JSON-RPC error, never write on stdout otherwise
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": {"code": -32700, "message": f"Message MCP invalide : {exc}"}}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
