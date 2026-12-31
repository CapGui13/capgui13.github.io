# Audit V107 — comparateur de petites cartes sans répétition

Base V106, commit `81ff36ee4f667ebabde5ec64d8c240713afb7fc1`.

## Le défaut constaté

R9 / AXxxxx, objectif quatre levées, affiche déjà en tête du détail :
« Garantie conditionnelle : 100 % avec le 6 et le 7 ; sinon 98,04 % ».
Après le calcul de comparaison, V106 répétait « 4 levées : 98,04 % à 100 % »,
puis séparément « 7 : possédé 98,04 % à 100 % ; absent 98,04 % » et la
même ligne pour le 6. Ces trois lignes sont entièrement déterminées par
la condition (et moins précises qu'elle). V107 conserve la garantie,
le badge MS, le risque identifié, les instructions et le représentant,
mais ne répète pas ces trois lignes. Même conclusion en inversant les mains.

## Règle, preuve et limites

Une suppression n'est autorisée que si un certificat conditionnel complet
et visible nomme exactement les réalisations à 100 %, et si toutes les
réalisations restantes ont une seule autre valeur. Le représentant doit
avoir l'une de ces deux valeurs ; le comparateur doit lui-même avoir terminé
le seuil et concorder exactement sur le nombre de réalisations et la plage.
L'indicateur interne est placé sur la garantie de l'objectif sélectionné,
jamais sur un autre objectif. Un objectif avec une plage partielle, plusieurs
valeurs non garanties ou une règle de possession non certifiée garde sa
comparaison. Le panneau et l'exemple concret restent disponibles. Aucun
calcul, choix du solveur, table certifiée, note tactique, saisie, cache ou
protocole n'est changé.

## Recettes

- 27 339 familles génériques et 1 118 saisies dérivées avec petites cartes
  précisées. 28 428 comparaisons exactes servies, 29 familles restent sur
  le repli existant. Vérification indépendante de 273 693 réalisations
  dont les courbes concrètes sont archivées, 67 665 seuils, 405 990 bornes
  par rang et 569 inversions ; 17 029 autres familles reposent sur le
  certificat d'invariance existant (non réestimé ici).
- 2 240 seuils conditionnels complets ; 955 à deux valeurs avec condition
  exacte, dont 57 dans le corpus dérivé. Les valeurs des 21 037 réalisations
  de ces seuils concordent individuellement avec les courbes archivées ;
  2 685 lignes de rang sont mathématiquement dérivables. Les 685 seuils
  à plusieurs valeurs hors 100 % et les 600 sans expression reconnue
  ne sont pas simplifiés. Le nombre 955 inclut des seuils qui ne sont pas
  proposés par l'interface : seuls les détails réellement visibles changent.
- 1 118 charges du corpus de V106, 1 602 objectifs affichés et vérifiés
  dans Chromium : 57 résumés redondants éliminés, 1 545 inchangés ; HTML
  du détail identique à l'attribut interne près. 171 mutations de couverture
  ou de plage refusées. Saisie réelle R9/AXxxxx, son inverse et six cas
  AR9/10xx avec ou sans 7 : note conditionnelle préservée ou absente selon
  la saisie ; changement d'objectif sans recalcul ni mutation des mains.
- Contrôle V91 réel : interruption du repli par le guide, reprise à la
  fermeture, changement d'objectif réutilisant la comparaison exacte. Les
  trois modes de guide distincts conservent 48 reprises sans requête,
  24 retours immédiats ; aucun changement de politique. Migration du cache
  V106 vers V107, deux enregistrements IndexedDB conservés et cache d'une
  autre application intact, lecture hors ligne vérifiée. Pas de test
  physique iPhone dans cette passe.

Scripts : `audit_v107_scan_inventory.cjs` et `audit_v107_binary_proof.cjs`
avec `MANIEMENTS_DIR` et `GENERIC_CORPUS` (généré par le script V106 sur le
corpus réel V100). `audit_v107_compare.cjs` prend `BASELINE_URL`,
`MANIEMENTS_URL`, `GENERIC_CORPUS` et `CHROMIUM`. Recette actual sur site
servi par HTTP local ; migration dans des copies de test distinctes.
