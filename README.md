# René Explorer pour Claude

Ce plugin branche Claude sur René Explorer, l'index de vos documents, mails et archives construit sur votre ordinateur :
dossiers clients et projets, devis, factures, comptes rendus, courriels, notes, documents techniques. Claude cherche les pièces, ouvre
le dossier d'un projet, lit chaque pièce en entier et calcule lui-même les totaux, en citant ses sources.

## Prérequis

- Windows 10 ou 11.
- René Explorer installé et démarré sur le même ordinateur : https://reneexplorer.com (installeur gratuit ; choisir le
  mode « Avec Claude »). Le plugin ne fonctionne pas sans lui.
- Python 3 accessible par le lanceur `py` (installé par l'installeur de René Explorer).

## Utilisation

Posez vos questions à Claude normalement, sans commande ni mot-clé : Claude consulte René Explorer de lui-même. « combien a-t-on facturé TTC sur la chaufferie 2025 de tel client ? », « liste les
projets de tel client », « quel délai avait-on annoncé sur tel devis ? ». La compétence `archives-rene-explorer` donne à
Claude la méthode : chercher, ouvrir le dossier, lire chaque pièce, calculer, citer.

Outils fournis (tous en lecture seule) : `rene_search` (recherche), `rene_list` (contenu d'un dossier),
`rene_read` (texte d'une pièce, par tranches), `rene_neighbors` (pièces liées), `rene_doc_topology`
(structure d'un document).

Le plugin fonctionne dans Claude Code et dans Cowork exécuté sur votre ordinateur. Pour le chat de Claude Desktop,
installez plutôt l'extension `ReneExplorer.mcpb` proposée sur https://reneexplorer.com.

## Ce que le plugin exécute, lit et envoie

- Il lance `server/mcp_server.py` (Python, bibliothèque standard uniquement, code lisible dans ce dépôt) avec
  `py -3`. Aucun paquet n'est téléchargé ni installé.
- Le serveur lit le fichier `%USERPROFILE%\.secondbrain\client.json`, écrit par René Explorer : adresse du service local
  et jeton d'accès à ce service. Il refuse toute adresse autre que `http://127.0.0.1`.
- Il lit `infra\.env` dans le dossier d'installation de René Explorer (par défaut `%LOCALAPPDATA%\René Explorer`), uniquement
  pour connaître le mode choisi à l'installation.
- Il n'envoie des requêtes qu'au service René Explorer local (`http://127.0.0.1`). Aucune connexion vers internet, aucune
  télémétrie, aucune écriture ni suppression de fichiers.
- Les extraits de documents que Claude demande pour répondre passent ensuite par Claude, comme tout résultat d'outil.

## Données

Vos fichiers et l'index restent sur votre ordinateur. Politique de confidentialité :
https://reneexplorer.com/confidentialite

## Licence

Voir le fichier LICENSE.
