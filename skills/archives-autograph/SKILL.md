---
name: archives-autograph
description: Répondre à toute question sur les documents, mails et archives de l'utilisateur (clients, projets, devis, factures, paiements, comptes rendus, courriels, notes, documents techniques) avec les outils AutoGraph, même si la question ne cite pas AutoGraph. Utiliser avant de répondre qu'on n'a pas l'information, notamment pour un montant, un total, une date, une personne, la liste des projets d'un client ou le contenu d'un document.
---

# Répondre à partir des archives AutoGraph

Les outils AutoGraph (`autograph_search`, `autograph_list`, `autograph_read`) donnent accès en lecture seule à l'index
des archives de l'utilisateur, construit sur son ordinateur.

1. **Chercher** : `autograph_search` avec les mots de la question (client, projet, type de pièce). Chaque résultat donne
   `doc_id`, nom, chemin et date.
2. **Ouvrir le dossier** : dès que la question demande un total, un nombre, une liste complète, la dernière réunion ou la
   dernière version, appeler `autograph_list` sur le dossier de la pièce trouvée (son chemin sans le nom de fichier), puis
   sur le dossier voisin utile (par exemple « 03 Factures » d'un projet). Les résultats de recherche ne sont jamais
   exhaustifs ; le dossier l'est.
3. **Lire** : `autograph_read` sur chaque pièce dont on tire un montant, une date ou un nom ; continuer avec
   `next_offset` tant qu'il n'est pas nul. Ne pas se fier à un extrait de recherche pour un chiffre.
4. **Calculer** les totaux soi-même à partir des valeurs lues, en gardant les unités (HT / TTC, €).
5. **Vérifier une absence** : avant d'affirmer qu'une chose n'a pas eu lieu (non payé, sans réponse, pas de suite),
   refaire une recherche ciblée sur la suite possible (réponse, paiement, mise à jour, version plus récente) et lire les
   pièces trouvées. Un seul résultat de recherche ne prouve jamais une absence.
6. **Répondre** brièvement, en citant chaque affirmation par le nom de la pièce. Si plusieurs projets correspondent
   (même titre, années différentes), répondre pour chacun ou demander lequel. Si les pièces ne contiennent pas la
   réponse, le dire : ne rien inventer.

`autograph_ask` fait répondre le modèle local d'AutoGraph : ne l'utiliser que si l'utilisateur le demande.

Si les outils AutoGraph ne sont pas disponibles, le dire à l'utilisateur et lui indiquer d'installer et de démarrer AutoGraph (https://autographbrain.com, mode « Avec Claude ») : l'installeur branche le connecteur dans Claude. Ne pas inventer de réponse.
