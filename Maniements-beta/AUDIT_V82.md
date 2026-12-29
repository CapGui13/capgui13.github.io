# V82 — Petites cartes minimales et explication tactique

## Nouvelle convention demandée
Les x désignent maintenant, pour le calcul de référence, les plus petites cartes libres entre 2 et 7. Remplir la main haute puis la main basse. AR9x / Xxx donne AR92 / 1043. Cette convention déplace le résultat de référence, pas les probabilités des teneurs concrètes ni l'ensemble des réalisations comparées. Le cache des résultats génériques est versionné séparément ; aucune invalidation des résultats concrets.

Exemples réels :
- AR9x / Xxx : référence AR92 / 1043, 3 levées 71,80 % ; 4 levées 8,72 %.
- R9 / AXxxxx : référence R9 / A105432, 4 levées 98,04 %, plage de garantie conditionnelle 98,04–100 % conservée avec badge MS.
- A9xx / Dxxx : A932 / D654, 3 levées 40,70 %, 2 levées 97,17 %.

## Rédaction de la famille AR9x / 10xx
À 3 levées, la ligne « tirer l'As, puis si D ou V est tombé tirer le Roi, sinon jouer petit vers R-9 » est certifiée pour les **20 réalisations concrètes** sans 7 dont l'optimum est 578/805. Les échecs sont exactement D-V ensemble derrière R avec au moins quatre cartes, ou D et V séparés avec le défenseur derrière R doubleton. Vérification des 64 allocations dans chaque réalisation et inversion par symétrie. Les 40 autres réalisations gardent leur propre stratégie, certaines ont un meilleur optimum.

Correction du conseil signalé : après avoir tiré l'As, si le 8 et une petite carte tombent, le 10 peut être un départ optimal grâce au 7. Tester les 60 réalisations et chaque observation de ce type dans les deux orientations du pli : 180/180 avec 7 détenu ; 0/120 quand le 7 reste dehors ; 36/60 lorsque 7 et 8 tombent ensemble. Le texte précise l'autre départ, sans imposer de réponse au troisième siège.

Les 30 réalisations avec le 7 détenu ont en outre un certificat optimal indépendant fourni par le moteur Rust libre (commit ed338dd7) ; chaque masque a été développé sur les allocations individuelles et sa pondération vérifiée avec le moteur de référence V81. La ligne commençant par l'As, puis imposant le 10 dans tous les cas 8 + petite, conserve chacun de ces certificats à l'aide d'une continuation optimale. Ne pas remplacer systématiquement « départ du 10 » par une impasse forçante à réponse automatique : dans 15/30 cas, une réponse fixée à l'avance par une règle naïve ne conservait pas ce même masque. La note ne prétend donc pas que toutes les continuations après le 10 sont bonnes.

## Recette
- 64 235 saisies (toutes les répartitions des sept rangs A à 8 et les nombres de x, plus 3 000 cas de petites cartes explicites) ; comparaison de 1 600 099 réalisations avec V81. Aucune allocation perdue, 55 741 représentants changés comme prévu.
- Test navigateur réel à 1366 et 320 px : saisie et inversion, exemple minimal, condition de garantie R9/AXxxxx, texte AR9x, note affichée uniquement quand pertinente. Migration V81 → V82 : cache concret relu en 0,893 s sans nouveau calcul, ancien résultat générique remplacé par le calcul minimal.
- Relecture de 961 anciennes réponses concrètes dans Chromium : valeurs, objectifs, mains, conseils et largeur identiques.
- Le moteur d'optimisation est inchangé ; seuls l'ordre de matérialisation, la clé de cache générique et la présentation évoluent. Pas de test physique Safari dans ce lot.

Scripts : `python audit_v82_materialize.py chemin/vers/engine_V81.py`, `python audit_v82_ar9_template.py`. Et `python audit_v82_spot_note.py` reproduit les 30 certificats et 360 observations. Le second génère les 60 réalisations et compare le jeu proposé au résultat exact ; le cas de référence est certifié sans réutiliser un résultat non optimal.
