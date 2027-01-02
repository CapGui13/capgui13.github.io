# V123 — rendre les preuves V3 accessibles au repli

Base V122 : `47f1a1baa5b4ae71e2dedf71ae767cbb2c5f491e`.

Sur 27 339 familles génériques, le raccourci V3 donne une réponse complète
pour 27 310. Lorsqu'une signature manque dans les 29 autres, il revient
au Worker natif. Celui-ci chargeait seulement les 9 873 anciennes courbes
de rank-proofs-v1, alors que beaucoup d'autres courbes exactes sont déjà
certifiées dans l'archive V3. Les recalculer gaspille le budget.

L'inventaire exhaustif récupère **236 signatures distinctes** déjà
certifiées, utilisables dans 21 des 29 familles résiduelles. Le supplément
de 10 349 octets ne remplace aucune preuve historique. Il est lu en
parallèle du fichier historique, paresseusement, uniquement lors d'un
repli. Les deux fichiers sont vérifiés séparément par SHA-256, l'ancien
reste prioritaire, le natif valide chaque courbe. En cas d'échec de lecture
de l'un, l'autre conserve son utilité. Le service worker le met en cache
dans son propre scope. Aucun changement de moteur, de données de l'archive
V3, de politique, de rendu, de saisie, de guide ni de cache numérique.
Les 29 familles ne sont pas annoncées comme complètement résolues.

## Recette et preuves

* JS : inventaire exhaustif des familles, 29 replis, 236 nouvelles
  signatures tirées à l'identique des données exactes V3, aucun doublon
  avec v1. Le raccourci V3 lui-même reste inchangé.
* Python : 754 réalisations orientées vérifiées indépendamment via
  `materialize` et `comparison_rank_signature`, les 236 courbes lues en
  Python sont identiques à leur source V3. Six A/B natifs à budget court.
* Worker Chromium 131 réel, huit paires A/B à budget volontaire de 1,8 s :
  +587 cellules de réalisations-seuils certifiées sur le lot. R9xxx/V pour
  2 levées 3→19/20 ; 9x/D10xx 5→57/60, valeurs constatées 0,89–5,17 % ;
  AD108x/- 1→4/6 pour 2 levées ; rotations et témoins RV9/x et D4/98753x.
  Les bornes entièrement certifiées dans les deux versions sont égales.
  Fichier supplémentaire corrompu : refus de la preuve et repli réel
  D4/98753x 2/2 réalisations. Aucun chiffre inventé.
* Recette UI au budget normal, R9xxx/V : 60,589 s→8,116 s après
  démarrage de la comparaison (86,6 % de réduction observée, incluant
  démarrage du Worker), contrepartie 8→19/20 répartitions certifiées pour
  deux levées. Intervalle affiché 35,53–65,73 % dans les deux versions et
  toujours explicitement partiel. Tous les objectifs prouvés et leurs
  badges, saisie, choix d'objectif et absence de requête supplémentaire
  identiques ; aucun débordement à 375 px ou 1366 px, zéro erreur JS.
  Ce résultat n'est pas une garantie de durée sur d'autres appareils.
* Migration réelle V122→V123 Chromium 131 : contenu IndexedDB inchangé,
  cache d'une autre application intact, lecture du supplément hors ligne
  après consultation en ligne, mêmes 19/19/20/20/20 réalisations-seuils,
  guide moyenne inchangé à 5/2 sans nouvelle demande de racine,
  zéro erreur JS. Pas de test physique iPhone.

Reproduire l'inventaire avec `node audit_v123_fallback_inventory.cjs`,
puis transmettre sa première ligne JSON au script natif.
Les recettes `audit_v123_fallback_{browser,actual,migration}.cjs` utilisent
deux copies statiques base/candidate du dossier et une copie de migration
V122, servies localement, le binaire CHROMIUM et le véritable WASM.
