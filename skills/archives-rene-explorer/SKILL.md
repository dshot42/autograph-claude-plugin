---
name: archives-rene-explorer
description: Répondre à toute question sur les documents, mails et archives de l'utilisateur (clients, projets, devis, factures, paiements, comptes rendus, courriels, notes, documents techniques) avec les outils René Explorer, même si la question ne cite pas René Explorer. Utiliser avant de répondre qu'on n'a pas l'information, notamment pour un montant, un total, une date, une personne, la liste des projets d'un client ou le contenu d'un document.
---

# Répondre à partir des archives René Explorer

Les outils René Explorer (`rene_search`, `rene_list`, `rene_read`) donnent accès en lecture seule à l'index
des archives de l'utilisateur, construit sur son ordinateur.

1. **Chercher** : `rene_search` avec les mots de la question (client, projet, type de pièce). Chaque résultat donne
   `doc_id`, nom, chemin et date.
2. **Ouvrir le dossier** : dès que la question demande un total, un nombre, une liste complète, la dernière réunion ou la
   dernière version, appeler `rene_list` sur le dossier de la pièce trouvée (son chemin sans le nom de fichier), puis
   sur le dossier voisin utile (par exemple « 03 Factures » d'un projet). Les résultats de recherche ne sont jamais
   exhaustifs ; le dossier l'est.
3. **Lire** : `rene_read` sur chaque pièce dont on tire un montant, une date ou un nom ; continuer avec
   `next_offset` tant qu'il n'est pas nul. Ne pas se fier à un extrait de recherche pour un chiffre.
4. **Calculer** les totaux soi-même à partir des valeurs lues, en gardant les unités (HT / TTC, €).
5. **Vérifier une absence** : avant d'affirmer qu'une chose n'a pas eu lieu (non payé, sans réponse, pas de suite),
   refaire une recherche ciblée sur la suite possible (réponse, paiement, mise à jour, version plus récente) et lire les
   pièces trouvées. Un seul résultat de recherche ne prouve jamais une absence.
6. **Répondre** brièvement, en citant chaque affirmation par le nom de la pièce. Si plusieurs projets correspondent
   (même titre, années différentes), répondre pour chacun ou demander lequel. Si les pièces ne contiennent pas la
   réponse, le dire : ne rien inventer.

`rene_ask` fait rédiger la réponse par un autre modèle que Claude, le modèle local de René Explorer exécuté par Ollama sur l'ordinateur de l'utilisateur : ne l'utiliser que si l'utilisateur le demande explicitement.
