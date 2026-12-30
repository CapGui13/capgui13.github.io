# V99 — le jeu en tête aussi lorsque les conditions portent sur les honneurs

## Problème utilisateur
AR107632 / 4, objectif 7 levées (6,78 %) : les deux honneurs manquants doivent être secs ensemble. V98 indiquait de tirer l'As puis le Roi, puis ajoutait une instruction dépendant de la chute du 5 et renvoyait sinon au guide. Le jeu en tête suffit dans toutes les configurations gagnantes : cette rédaction est inutilement complexe. ARD1032 / 4 (6 levées, 51,68 %), AR10763 / 5 (5 levées, 38,76 %) et les familles de Dame sèche présentent le même problème.

## Principe et limites
La preuve V73 de jeu naturel était réservée aux certificats de répartition purs. Conserver cette voie, et étendre la vérification aux certificats en clauses (position, longueur, main exacte, répartition) et aux configurations groupées, sans modifier la probabilité ou la politique du guide. Valider tous les rangs, longueurs, groupes, le nombre de configurations et la fraction exacte. Rejeter les certificats asymétriques avant de calculer la ligne en tête, puis vérifier **chaque** allocation et chaque réponse légale de la défense avec la ligne fixe déjà utilisée par V98. Il faut une égalité du masque de réussite, non seulement de la probabilité. Les déblocages délicats restent exclus par la garde existante ; aucune extension de la définition du plancher naturel ou du badge MS.

## Recette
514 charges exactes du corpus V96 dans les deux orientations ; 20 projections simplifiées, 494 identiques. 22 preuves supplémentaires (deux déjà traitées par la règle spéciale R9/A107654), 768 allocations défensives rejouées indépendamment en Python avec des suites de cartes et des combinaisons, fraction exacte recomposée. Pour les 20 rendus changés, conditions, pourcentages, boutons et cartes de sécurité identiques. 22 certificats de groupes reconstruits avec ordre des cartes inversé, 22 orientations opposées acceptées, 22 fractions altérées, 66 certificats invalides et 22 substitutions symétriques de même poids mais de configurations différentes rejetées. Les comparaisons de temps du rendu sont bruitées par les tâches parallèles ; aucun gain de vitesse annoncé.

Trois parcours Chromium 1366/375/320 (R9/AXxxxx, V8/A92x, ARD1032/4), clic, retour arrière, fermeture/réouverture, sans erreur ni débordement. Migration V98→99 réelle et réouverture hors ligne, deux records IDB et cache d'une autre application conservés.

## Reproduction
Sur un dossier contenant baseline-site/Maniements (V98), candidate-site/Maniements (V99) et native.jsonl (corpus V96), copier les scripts audit_v99_*. Lancer audit_v99_compare.cjs avec un serveur local port 18850 et CHROMIUM ; puis audit_v99_independent.py et audit_v99_mutations.cjs (18854). audit_v99_actual.cjs (18851), audit_v99_guide.cjs (18852), audit_v99_migration.cjs (18853, migration-site/Maniements initialement V98). 

**Recette réelle de saisie :** 8 comparaisons A/B après saisie, changement de combinaison, puis retour. ARD1032/4, 4/AR107632, ARV10743/98, AR10763/5 et ARXxxxx/x simplifiés ; AR8743/D5 (déblocage), R9/AXxxxx (MS) et V8/A92x (petites cartes) inchangés. Toutes les courbes et tous les textes au retour sont identiques aux premières consultations de leur version. Pas de test sur iPhone physique.
