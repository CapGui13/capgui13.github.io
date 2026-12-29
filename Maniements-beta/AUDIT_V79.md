# V79 — Probabilité conditionnelle et comparaison des maniements

## Objectif et limites

Deux extensions demandées le 29 décembre : voir évoluer la probabilité de réussite pendant le parcours et comparer deux stratégies complètes, indépendamment de la moyenne et des simples valeurs de départ. Le modèle reste le même : une couleur, communications extérieures illimitées, défense optimale, pondération exacte des répartitions compatibles. La probabilité conditionnelle n'est pas une prédiction psychologique de la carte choisie par un adversaire.

### Parcours

La valeur exacte du meilleur choix du déclarant est affichée près des levées déjà gagnées. À un tour défensif, une tentative exacte facultative de 200 ms réutilise la même frontière ; aucun résultat estimé si elle ne se termine pas. Un nouvel état s'affiche immédiatement avec une valeur non déterminée jusqu'à réception du résultat. Objectif atteint/impossible : 100/0 %. Dans le parcours recommandé de sécurité, « Objectif seul » distingue l'optimum du seuil supérieur **sans** imposition de la garantie inférieure ; le statut et les couleurs certifiées de V78 restent en vigueur. L'objectif moyenne maximale n'est pas concerné.

Recette indépendante : 16 parcours complets, 140 états défensifs comparés à un TargetSolver frais avec budget long, toutes les fractions exactes concordent ; les autres champs V78 sont inchangés. Coût additionnel natif sur ces états : moyenne 0,62 ms, maximum 29,4 ms. Chromium/WASM : R9/A107654, 4 levées, 100 % au départ, 96,09 % après l'As, 100 % après la Dame observée ; retour à 96,09 % après annulation, 100 % après effacement. Pour 5 levées, guide recommandé : « Objectif seul : 81,96 % ». Pas de résultat périmé.

### Comparer deux maniements

La fonctionnalité est dans les détails avancés. Choisir deux cartes de départ et l'objectif existant. Chaque départ fixe une optimisation de **toute la continuation**, sans information cachée : frontière exacte par seuil puis vérification séparée de la faisabilité de son masque de réussite. En cas de coût trop élevé, repli sur la faisabilité exacte à premier coup fixé ; si la preuve reste incomplète, aucun chiffre estimé. Le résultat est celui d'une politique optimale certifiée pour chaque départ, pas de l'ensemble de toutes les politiques ex æquo ; deux politiques de même probabilité peuvent avoir des configurations gagnantes différentes.

Les quatre groupes (les deux réussissent, A seul, B seul, aucun) partitionnent les répartitions. Les chances sont pondérées par les poids exacts, pas par le nombre brut de configurations. Les cas divergents peuvent être détaillés carte par carte avec Est/Ouest. Le calcul à la demande est borné, annulable et ne modifie ni les données d'entrée, ni les objectifs principaux. Le départ du parcours interrompt la tâche facultative. Pas de nouvelle archive ni de modification du cache numérique principal.

Exemple : R9/A107654, 5 levées. Tirer le Roi et jouer le 4 donnent chacun 81,96 %, mais 73,48 % de répartitions sont gagnantes pour les deux, 8,48 % pour A seule, 8,48 % pour B seule, 9,57 % pour aucune. Pour 4 levées, le 4 couvre en plus une configuration de 5/0 (1,96 %) ; 98,04 contre 100 %. C'est précisément la différence qu'un simple tableau des premiers coups ne faisait pas apparaître.

Cinq cas (R9/A107654 objectifs 4 et 5, RV97/643 objectif 2, D9/V87532 objectif 4, AV3/RX5 objectif 3) contre-éprouvés indépendamment, puis inversion des deux mains et inversion A/B. Fractions, comptes, groupes de partage, cartes divergentes et rejet des entrées invalides concordent. Chromium : tableau exact, objectif changé sans stale, mains inchangées, annulation par ouverture du parcours réussie.

### Vérification demandée en parallèle : A9xx/Dxxx

60 réalisations des petites cartes recalculées avec TargetSolver : toutes 1 levée certaine, 2 levées 447/460 (97,17 %), 3 levées 234/575 (40,70 %), 4 impossibles. Petit vers la Dame est optimal pour 2 ; sur le témoin choisi, seul R sec derrière la Dame avec V-10-8-x de l'autre côté fait échouer. Tirer l'As est optimal pour 3 ; les conseils de continuation peuvent être condensés davantage, à partir de la table exacte, sans changement de probabilités. Ce chantier de rédaction est distinct de V79.

Intégration : test Chromium/WASM à 320 px sans débordement horizontal document ; basculement de 5 à 4 levées efface les résultats de comparaison devenus caducs, sans toucher les deux mains. Migration Service Worker V78→V79 : résultat de D9/V87532 rappelé en 1,639 s sans nouvelle requête de combinaison ; preuve de sécurité disponible et nouveau compteur correct. Les fonctions originales des trois solveurs numériques sont AST-identiques à V78 ; deux ajouts facultatifs au chemin de consultation. Le script autonome `audit_v79.py` reproduit les cas exacts, les rotations et les probabilités conditionnelles.

Dernière recette : 961 réponses exactes anciennes rejouées dans Chromium sur V78 et V79 ; tous les objectifs, conseils, conditions, mains et largeur document sont identiques. Les deux fonctionnalités ne changent que les éléments facultatifs du parcours ou des détails avancés. Recette ciblée 320 px ; iPhone physique à confirmer pour cette version.
