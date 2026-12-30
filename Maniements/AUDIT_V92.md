# V92 — extension de la comparaison des petites cartes

Base V91 (`032d77d83abea210b8f95be9421af03ed9b1f953`). Aucun changement du moteur, des maniements, des règles de jeu, du guide, de la saisie ni du cache numérique. L'archive V2 est conservée ; V3 est chargée à la demande, vérifiée par taille et SHA-256, mise en cache dans le seul scope Maniements. Le repli isolé exact est inchangé.

## Résultat quantifié

| Indicateur | V91 / archive V2 | V92 / archive V3 |
|---|---:|---:|
| Courbes exactes | 81 224 | 81 397 |
| Familles génériques entièrement résolues sans Worker | 27 276 | 27 310 |
| Familles restant sur le repli | 63 | 29 |
| Saisies partiellement précisées ciblées (366 dérivées des familles non couvertes) | 102 | 259 |
| Taille de l'archive comprimée | 415 724 octets | 416 553 octets |

34 des 63 dernières familles (54 %) sont couvertes, total 99,89 % des 27 339 familles génériques. Les 366 saisies partielles ne constituent pas une estimation représentative de toutes les saisies ; elles sont délibérément ciblées sur le problème.

## Preuves

304 signatures non archivées : le calcul Rust/WASM a terminé avec 1 235 objectifs (aucune interruption retenue), puis le solveur natif a vérifié chaque masque de réussite, pondération, partition et faisabilité. Cela certifie leurs bornes inférieures, mais ne suffit pas à démontrer leur optimalité. Pour V92, seules les courbes dont **toutes les bornes supérieures sont indépendamment égales** aux bornes inférieures sont ajoutées. Les bornes supérieures proviennent soit de la borne par répartition, soit de la borne par carte de départ, soit de l'optimisation indépendante FeasibleSolver/TargetSolver, soit du total des poids. Le graphe d'encadrement monotone par 1 313 échanges de rangs adjacents (mêmes hypothèses que V71) permet d'étendre ces preuves, sans interpolation. Sur 1 235 objectifs 1 069 avaient une borne supérieure directe au moment de figer la recette ; 1 103 sont rigoureusement encadrés après propagation. 173 courbes complètes, 131 non intégrées. Aucun score inabouti n'est présenté comme exact ; les 29 familles non couvertes continuent avec le repli antérieur.

`rank-scan-v3-provenance.json` contient les masques et méthodes de preuve, **pas** une table consommée par l'application. `python verify-rank-scan-v3.py` vérifie les signatures, les poids, le graphe par toutes les réalisations des familles ciblées, l'égalité des bornes et la reconstruction octet logique de la nouvelle archive. `--replay` permet de recalculer les preuves de faisabilité et d'optimalité directes (long). Les valeurs des 81 224 courbes V2 restent identiques. Le solde des preuves Rust non intégrées doit rester distinct des résultats entièrement certifiés.

## Recette réelle

- Catalogue JS : 27 339 familles, 27 276 réponses antérieures identiques (hors désignation interne de méthode), 34 nouvelles. Comparaison exacte avec les courbes Rust complètes sur les 27 310 familles servies ; 366 saisies partielles, 157 supplémentaires ; 191 inversions de nouveaux résultats.
- Chromium : 68 nouvelles consultations (34 familles × 2 orientations), 0,433 s pour le lot après ouverture, une seule requête archive et aucun chargement préalable. Saisie réelle A / D108xx et inverse : 15/15 réalisations, 0,289 et 0,369 s après résultat principal ; A9 / D8xx : 15/15, 0,340 s. Aucun Worker de comparaison appelé. Pour V91 les deux mêmes saisies ont déclenché un Worker et restaient partielles au contrôle borné à 60 s ; les limites observées de V91 ne constituent pas un temps complet ni une promesse pour tous les appareils. A / D108xx, objectif 3, 31,01–45,54 %, 7 possédé 45,54 %, absent 31,01 % : résumé exact, sans changement des mains. A9 / D8xx, objectif 3, 0,89–2,83 % ; 7 possédé 2,83 %.
- Archive volontairement corrompue : refus SHA-256 et repli réel D4 / 98753x, 2/2 réalisations ; aucune erreur JavaScript.
- Migration service worker V91→92 réelle après `controllerchange`, fermeture/réouverture hors-ligne : l'archive V3 préalablement consultée reste disponible, deux enregistrements IndexedDB exacts, cache d'une autre application intact, conseil identique. Cache v2 et anciens onglets restent compatibles avec leurs propres fichiers. Aucun test physique iPhone dans cette passe.
- Après stabilisation du service worker (V3 en cache-first comme V2), les 18 parcours Chromium à 1366/375/320 px passent : 176/180 retours/rejeu sans nouvelle requête. Modes conjoints sécurité, places vacantes et moyenne : 48/48 réutilisations. Les comparaisons restent préemptibles ; le code du parcours est inchangé.
- Candidat figé à 173 courbes : la campagne de contrôle a continué en parallèle et a donné une courbe supplémentaire confirmée après le gel. Elle n'est pas ajoutée à cette version déjà recettée.

Rejouer les tests JS : `node audit_v92_catalogue.cjs . audit_v92_added.json`, puis `CHROMIUM=/chemin/chromium MANIEMENTS_URL=http://127.0.0.1:8000/Maniements/ node audit_v92_browser.cjs` (serveur HTTP local, dossier contenant Maniements). Pour les recettes de migration, préparer des copies de V91 et V92 dans `baseline-site/`, `migration-site/` et `site/` comme les versions précédentes ; ne pas effacer de stockage réel.
