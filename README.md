# René Explorer pour Claude

René Explorer est un logiciel qui indexe, sur votre ordinateur, vos documents, mails et archives : dossiers clients et
projets, devis, factures, comptes rendus, courriels, notes, documents techniques. René cherche, René lit, René trouve, et
Claude répond en citant la pièce exacte.

Ce plugin apporte à Claude la méthode pour bien s'en servir, sous forme d'une compétence (`archives-rene-explorer`) :
chercher, ouvrir le dossier, lire chaque pièce en entier, calculer soi-même les totaux, vérifier une absence, puis
répondre brièvement en citant chaque source.

## Ce que contient le plugin

- Une seule compétence, en texte : `skills/archives-rene-explorer/SKILL.md`.
- Aucun serveur, aucun script, aucun programme : le plugin n'exécute rien, ne télécharge rien et n'envoie rien.

## D'où viennent les outils

La compétence s'appuie sur les outils en lecture seule fournis par le logiciel René Explorer lui-même, lorsqu'il est
installé et démarré sur votre ordinateur :

- `rene_search` : recherche dans l'index de vos archives ;
- `rene_list` : contenu d'un dossier ;
- `rene_read` : texte d'une pièce, par tranches ;
- `rene_neighbors` : pièces liées ;
- `rene_doc_topology` : structure d'un document ;
- `rene_ask` : réponse rédigée par le modèle local de René Explorer (voir ci-dessous).

Sans René Explorer, la compétence n'a rien à interroger et Claude répond normalement.

## Réponses rédigées par un autre modèle

L'outil `rene_ask` fait rédiger la réponse par un autre modèle d'IA que Claude : le modèle local choisi à l'installation
de René Explorer, exécuté par Ollama sur votre propre ordinateur. La compétence demande à Claude de ne l'utiliser que si
vous le demandez explicitement. Tous les autres outils renvoient seulement des extraits de vos pièces, et c'est Claude
qui rédige la réponse.

## Données

Vos fichiers et l'index restent sur votre ordinateur : les outils de René Explorer ne lisent que l'index local et ne
modifient ni ne suppriment aucun fichier. Les extraits que Claude demande pour répondre passent par Claude, comme tout
résultat d'outil. Politique de confidentialité : https://reneexplorer.com/confidentialite

## Licence

Voir le fichier LICENSE.
