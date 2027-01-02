# V124 — effets des petites cartes par objectif

Base V123 : `927c90437bd4408bca759048f911dd5404c13da0`.

L'ancien repli natif calculait les effets de possession d'un rang seulement
si toutes les réalisations de **tous** les objectifs étaient certifiées.
Cette condition globale masquait des intervalles déjà entièrement prouvés.
La projection choisit désormais exclusivement les objectifs non invariants
avec exactement `total` réalisations certifiées. Elle calcule les mêmes
bornes par possession à partir des mêmes courbes, sans changement des
optimiseurs, des probabilités, des limites, des archives, des versions ou
clés numériques, des conseils ni du guide. Un seuil incomplet ne reçoit
jamais d'effet de rang. Aucun nouveau calcul ni nouvelle action utilisateur.

## Cas réel

R9xxx / V, objectif 3, 20 réalisations : 0,8881987578 à 2,3416149068 %.
En l'absence du 7, ou en l'absence du 6, 0,8881987578 % ; si chacun est
possédé, intervalle 0,8881987578 à 2,3416149068 % (intervalles par rang,
pas affirmation que sa présence seule suffit). La V123 ne montrait que
les exemples extrêmes malgré les 20 preuves. L'objectif 2 (19/20, valeurs
constatées 35,53–65,73 %) reste explicitement partiel et conserve ses exemples.

## Recettes

- TargetSolver indépendant sur les 20 réalisations (numérateurs 92 378 ou
  243 542 / 10 400 600). Reconstitution indépendante des groupes par rang
  et par siège dans les deux orientations ; 4 effets et 8 intervalles
  exacts. Comparaison native V123/V124 dans les deux orientations.
- Recette Chromium 131 réelle, V123/V124 à 1366 et 320 px : quatre saisies,
  mêmes objectifs, mêmes courbes [20,19,20,20,20], 3→2→3 levées, mêmes
  valeurs et exemples partiels, deux effets exacts nouveaux par orientation,
  un seul appel de comparaison, aucune modification de saisie, aucun
  débordement ni erreur JS.
- 14 paires de contrôles natifs à délai court (x, chicane, rotations et
  différentes longueurs) : 2 réponses exhaustives identiques octet pour
  octet comme données JSON, 10 seuils exacts communs dans les résultats
  incomplets égaux ; aucun effet sur un objectif incomplet. Les autres
  couvertures bornées peuvent varier selon le temps disponible.
- Migration réelle V123→V124 : deux entrées préexistantes de la base
  IndexedDB identiques, cache d'une autre application intact, preuve
  hors ligne et en ligne [20,19,20,20,20] avec effets du seuil 3 identiques,
  guide moyenne inchangé (5/2, aucune demande de racine). Le premier test
  à délai artificiellement court n'avait pas certifié le dernier cas ;
  la recette au délai normal a réussi. Pas de test physique iPhone.
