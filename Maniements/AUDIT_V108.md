# V108 — Exemples chiffrés de changements de départ selon les petites cartes

L’alerte « le maniement optimal peut changer » était exacte mais abstraite.
Pour V8 / A92x, par exemple, les deux réalisations V8 / A932 et V8 / A972
imposent des mains de départ opposées. La note donne les cartes optimales
et les probabilités exactes arrondies à deux décimales : 3 ou 2, main basse,
19,54 % ; V ou 8, main haute, 77,05 %. Il s’agit d’exemples compatibles, pas
une règle sur toutes les réalisations ni une nouvelle condition de réussite.

## Certification

Les 1 128 témoins originaux et 14 témoins supplémentaires de V94 ont été
réexaminés par le solveur WASM avec budget borné : 1 133 résultats complets,
9 inachevés. Les 243 paires ayant des mains de départ optimales disjointes
et l’écart exact annoncé ont été rejouées indépendamment par TargetSolver
natif pour chaque carte légale. 212 paires (424 teneurs) ont toutes leurs
fractions et départs vérifiés ; 31 non certifiées dans le budget restent
sans exemple. Les 890 autres paires gardent le texte existant, sans prétendre
que leur changement se limite à la première carte. L’intégralité des tables
initiales d’alertes et tous les écarts sont inchangés.

La projection n’affiche qu’un exemple pour un objectif muni d’une alerte
existante, avec exactement son écart et toutes les cartes déjà connues
compatibles dans les deux réalisations. Les mains sont inversées si besoin.
Les résultats concrets, les objectifs sans départs prouvés et les entrées
sans alerte ne reçoivent aucun exemple. L’exemple ne change ni les saisies,
ni les probabilités, ni les conditions, ni les conseils ou le parcours.

Comparatif sur 234 346 saisies orientées (dont 81 142 concrètes) : toutes les
alertes originales identiques ; 1 870 exemples, moitié orientations inverses,
chaque teneur, carte optimale, côté et pourcentage contrôlés avec le certificat.

Reproduction : `node audit_v108_spot_scan.mjs <dossier V107>` produit le corpus
Rust. `python audit_v108_spot_native.py <V107> <corpus>` vérifie les candidats
avec TargetSolver. `python build-spot-v108.py <V107> <candidate> <certificats>`
reconstruit l’interface et la table. `node audit_v108_spot_compare.cjs <V107>
<candidate> audit_v108_spot_certificates.jsonl` vérifie les projections.
Les certificats conservent les fractions de chacun des départs.

Recette finale : six comparaisons Chromium réelles (V8/A92x, inversion,
V8/A9xx, V8/A932 concret, R9/AXxxxx, R82x/V9) ; HTML identique après retrait
des seuls exemples, mêmes saisies, probabilités et badges, aucune erreur.
Trois parcours à 1366, 375 et 320 px : choix, retour, réouverture, historique
identique et absence de débordement. Migration V107→V108 : deux anciens
records IndexedDB préservés, cache d'une autre application intact, nouvelle
note vérifiée après fermeture/réouverture hors ligne. Le premier essai de
migration comparait les records après une nouvelle saisie, ce qui modifiait
normalement la valeur du cache ; le test corrigé compare avant cette saisie.
Aucun test physique iPhone. Les trois actifs modifiés sont index.html,
spot-alerts.js (table appendue) et sw.js ; moteur, transport, archive, analyse
de garantie et guide inchangés.
