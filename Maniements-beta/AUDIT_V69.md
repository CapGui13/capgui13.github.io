# Audit d’efficacité de Maniements — V68 → V69 (28 décembre 2026)

Périmètre : expérience réelle sur PC, calculs, pertinence pédagogique, petites cartes, parcours guidé. Le contrôle sur iPhone physique est reporté à la demande du responsable produit. Le moteur mathématique Python n'a pas été modifié.

## 1. Recette de départ

Chromium 1280 × 900, application et Worker WASM réels, fichier source du commit V68 vérifié. 30 saisies (dont saisies concrètes, `x`, permutations, chicane et répétition), 54 objectifs consultés, 4 badges MS. Aucune erreur JavaScript, aucun dépassement horizontal, aucun calcul principal en échec. La médiane de disponibilité du résultat principal est de 1,97 s ; le maximum observé est de 6,52 s. Ces temps incluent les 450 ms d'attente de stabilisation de saisie et ne sont pas des promesses pour tous les PC.

Le calcul de comparaison automatique est en revanche le point de friction principal : médiane 6,83 s sur dix comparaisons non mémorisées, une supérieure à 20 s. Une permutation R9/AXxxxx → AXxxxx/R9 faisait aussi apparaître « 6,78 % à 6,78 % » et deux faux effets de petites cartes dus à la représentation flottante de probabilités égales.

| Combinaison | V68 | V69 (archive exacte) |
|---|---:|---:|
| R9 / AXxxxx | 7,073 s | 0,262 s |
| AXxxxx / R9 | 9,603 s | 0,162 s |
| ARXx / xxx | 3,115 s | 0,167 s |
| RV9x / xxxx | 7,289 s | 0,176 s |
| AXxxxx / - | 9,790 s | 0,171 s |
| 98xxxx / - | 5,801 s | 0,168 s |
| x / 98xxxx | 5,006 s | 0,152 s |
| V9x / Rx | >20 s | 0,165 s |
| DVxx / Axxx | 3,277 s | 0,176 s |
| Axx / Dxxx | 6,595 s | 0,143 s |
| **Médiane** | **6,834 s** | **0,168 s** |

Le délai est mesuré depuis l'apparition du résultat principal jusqu'au résumé visible. La dernière répétition en cache est ~3 ms, hors temps de rappel de la combinaison principale. Résultats et conseils des 25 objectifs des 11 combinaisons communes aux recettes comparatives strictement identiques.

## 2. Optimisation vérifiée

`rank-scan-v1.bin` contient 81 130 courbes entières précédemment certifiées (dénominateur 10 400 600), réconciliées sans une seule contradiction entre six sources de preuves. Archive gzip 415 288 octets, chargée à la demande, SHA-256 validé avant décompression. Pas de nouveau chargement WASM pour une comparaison entièrement prouvée.

Le calcul local énumère uniquement les réalisations compatibles avec la saisie et utilise les mêmes signatures de rang que le moteur. Deux cas permettent un résultat :

- chaque signature compatible a une courbe exacte (ou relève du cas déterministe déjà prouvé dans le moteur) ;
- les deux extrêmes ont exactement le même vecteur entier : remplacer une petite carte alliée par une carte plus haute ne peut pas faire perdre au camp une levée gagnée avec la politique précédente. Les allocations adverses et les observations se relabellent bijectivement ; on peut rejouer la même politique, en supposant les rentrées extérieures disponibles. Les croisements entre cartes alliées ne changent pas le camp gagnant. Le vecteur de l'extrême bas minore donc chaque courbe et celui de l'extrême haut la majore. Leur égalité certifie l'invariance de toutes les réalisations, y compris les sous-ensembles où quelques petites cartes sont précisées. Aucun raccourci par interpolation quand les extrêmes diffèrent.

Une contradiction avec une véritable courbe connue invalide le raccourci. Une archive absente, altérée, non décompressable, un manque de preuve, ou une incompatibilité retourne au Worker exact de V68. Les fréquences sont comparées en poids entiers, pas par l'égalité exacte des flottants issus de calculs différents.

Validation indépendante par catalogue : 793 951 dispositions, 27 339 familles, 27 241 entièrement certifiées par le raccourci (99,64 %), 98 à traiter par le Worker exact (0,36 %). 156 120 vérifications de bornes, 76 056 bornes conditionnelles, 27 241 inversions. 11 058 échantillons partiellement précisés, 11 044 résolus, 14 renvoyés au Worker, 221 281 comparaisons avec les témoins connus, et 11 044 inversions. 448 156 vérifications des conditions de garantie existantes, dont 318 168 tests de formulation conditionnelle. Recette en navigateur réel : résumé ciblé, aucun changement de teneur, comparaison sans Worker sur les dix exemples, permutation sans effet fantôme, historique, remise à zéro, retour arrière, reprise du modal et retour navigateur. Une archive volontairement invalide est refusée ; le Worker rend la même plage exacte dans le test R9/AXxxxx. Cinq autres parcours (ARX97/654, RD8/9765, A987/R65, V9x/Rx, RV10986/chicane) : 40 cartes jouées, historique suivi, effacement correct, ouverture 0,14–1,85 s et aucune action supérieure à 0,104 s sur ce parcours. Zéro erreur JavaScript.

Les fichiers de preuve ont été constitués à partir des campagnes exactes déjà effectuées, sans utiliser les lignes au statut `budget`/`error`. Sources SHA-256 :

- rank-proofs-v1.json : `5b5670061a8bd31fe29c05a16417b7a91fca215c70d128994c86f9ecba414adf`
- extremes.jsonl : `c0852ccb32dd67a6fc052ac222c4dd67d319d53010e5e1f8492480b6bdbfa06a`
- roots.jsonl : `d2d4b02518be78c2930740dd3e9a9cb11b7c7f59b8ef103427f0b5fd89a4f340`
- joint.jsonl : `83ae1582be101e15e39b1d33335bf4c2c503244e7b327ffe99dfe7d91aece8fe`
- root_joint.jsonl : `c538b0f06a7ea917cb5a5705f30e3b8fa158bc7b2e70d0b7c67cc78c587e4772`
- joint_direct.jsonl : `958a27dec425c4b460f2dfa5d080a3db043278f859af07bc781749a9d98234a5`
- catalogue.json : `9dee131890c26837ff0f1506c9e5e87498d5e62f38d55d8141b26b09fa348822`

## 3. Ce qui reste améliorable (classement par impact)

1. **Pédagogie des cas complexes.** 11 conseils sur 54 dépassent 500 caractères (23 dépassent 350 ; titre et conditions compris). Exemples : RD8/9765 pour 3 levées, A98/DV765 pour 5, A987/R65 pour 3, ARX97/654 pour 5. Les sous-cas sont parfois difficiles à lire malgré l'exactitude du parcours. Produire des simplifications seulement lorsqu'elles conservent le même témoin pour toutes les observations compatibles ; sinon mieux guider vers le pli par pli. Ne pas supprimer à l'aveugle des couvertures qui peuvent être décisives.
2. **Temps du calcul principal pour les familles difficiles.** La comparaison est améliorée, mais 6,52 s ont été mesurées pour la combinaison V9x/Rx. Examiner le temps par cible, le préchauffage et la réutilisation des preuves sans substituer une courbe seule à un conseil ou un certificat de sécurité.
3. **98 familles hors raccourci, non assimilables à des erreurs mathématiques.** Leur calcul retombe sur le Worker. Étendre en priorité les preuves de ces familles si la latence réelle le justifie. L'inventaire des effets stratégiques n'est pas exhaustif ; l'égalité des probabilités ne prouve pas l'égalité des maniements.
4. **iPhone physique : reporté.** Aucun travail graphique mobile dans cette passe.

## 4. Régression et limites

Le moteur et les caches principaux sont identiques, les données ne sont ni extrapolées ni remplacées par une moyenne. L'archive est une accélération optionnelle de la seule comparaison. Les fichiers de preuve sont immuables et mis en cache après téléchargement, sans forcer une augmentation du premier chargement. L'audit de 30 combinaisons ne permet pas de déclarer tous les textes pédagogiques parfaits ; seuls les contrôles ci-dessus sont établis.
