# AutoGraph pour Claude

AutoGraph est l'index de vos documents, mails et archives, construit sur votre ordinateur : dossiers clients et
projets, devis, factures, comptes rendus, courriels, notes, documents techniques. Ce plugin apprend à Claude à s'en
servir : chercher les pièces, ouvrir le dossier d'un projet, lire chaque pièce en entier, calculer lui-même les totaux
et citer ses sources.

## Prérequis

- Windows 10 ou 11.
- AutoGraph installé et démarré sur le même ordinateur : https://autographbrain.com (installeur gratuit ; choisir le
  mode « Avec Claude »). L'installeur branche lui-même le connecteur AutoGraph dans Claude Desktop. Le plugin ne fonctionne pas sans lui.

## Utilisation

Posez vos questions à Claude normalement, sans commande ni mot-clé : « combien a-t-on facturé TTC sur la chaufferie
2025 de tel client ? », « liste les projets de tel client », « quel délai avait-on annoncé sur tel devis ? ». La
compétence `archives-autograph` donne à Claude la méthode : chercher, ouvrir le dossier, lire chaque pièce, calculer,
citer.

Outils utilisés (fournis par le connecteur AutoGraph, tous en lecture seule) : `autograph_search` (recherche),
`autograph_list` (contenu d'un dossier), `autograph_read` (texte d'une pièce, par tranches).

## Ce que contient ce plugin

Uniquement une compétence (des instructions en texte pour Claude). Il n'exécute aucun programme, ne télécharge rien
et n'envoie rien. Le connecteur AutoGraph, installé par l'installeur d'AutoGraph, ne parle qu'au service AutoGraph
local (`http://127.0.0.1`) ; les extraits de documents que Claude demande pour répondre passent ensuite par Claude,
comme tout résultat d'outil.

## Données

Vos fichiers et l'index restent sur votre ordinateur. Politique de confidentialité :
https://autographbrain.com/confidentialite

## Licence

Voir le fichier LICENSE.
