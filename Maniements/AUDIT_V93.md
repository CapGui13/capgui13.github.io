# V93 — synchronisation des garanties de petites cartes

Base V92 (Maniements dans le HEAD `f9c8b055f077fc376dfd08254a4db4aa4f35451c`). L'archive V3 de courbes est inchangée. Aucun nouveau calcul ni changement du moteur, de l'interface, de `spot-alerts.js`, du guide ou du stockage numérique. La table de seuils utilisée dès l'affichage principal était restée partiellement en retard sur l'archive certifiée.

## Cas réels

- A / D1085x (et inverse) : objectif 2, auparavant 86,88 % uniquement, désormais **86,88 à 100 %**, MS, condition exacte « 100 % avec le 7 ; sinon 86,88 à 87,85 % ».
- A9x / D10xx : 2 levées à 100 % pour toutes les réalisations, désormais MS au-dessus du plancher naturel, plutôt que « Exemple de calcul ».
- 108 / RV2x : 1 levée à 100 % pour les cinq réalisations compatibles, désormais MS ; objectif 3 de 0 à 0,89 % (notice de seuil masqué).
- RV9xxx / chicane, objectif 1 : la plage 95,60 à 100 % est exhaustive ; plus de mention « valeurs constatées ». L'alerte stratégique préexistante demeure inchangée.
- R9 / A10xxxx (98,04 à 100 %, 6 et 7), R9 / A107654 (100 %) et D4 / 98753x : objectif choisi et badge inchangés.

## Provenance et preuve

`build-boundary-v93.cjs` complète la table existante uniquement avec les valeurs entières déjà certifiées de V3. Pour chaque famille couverte dont la courbe varie et traverse 0 ou 100 %, les réalisations exhaustives sont énumérées ; les nouvelles garanties globales sont ajoutées seulement quand toutes les réalisations sont à 100 %. Pour les 29 familles génériques restantes, seules les réalisations disposant d'une courbe indépendante sont ajoutées ; le nombre effectivement couvert reste comparé au nombre possible de la saisie. Aucune valeur inconnue n'est extrapolée. Les familles invariantes gardent leur voie actuelle. 63 familles enrichies, dont 10 encore partiellement couvertes ; 8 lignes supplémentaires, 33 complétées, 236 valeurs ajoutées et 48 garanties globales étendues. Le fichier gagne 1 407 octets. L'inventaire `audit_v93_delta.json` documente précisément les changements.

`verify-boundary-v93.py` décode la table et reconstruit indépendamment la signature de chaque réalisation. Les 2 588 anciennes lignes (78 281 variantes) sont strictement conservées ; les 236 nouvelles variantes correspondent exactement à V3 ; les 48 garanties globales sont vérifiées sur 867 allocations. La table de variation **stratégique** n'est pas modifiée : une variation numérique ne démontre pas un changement de maniement.

Audit JS initial : 27 339 familles génériques + 18 432 saisies partiellement précisées ciblées, 256 557 seuils couverts. 118 plages non exhaustives ou absentes, 29 garanties non reconnues au-dessus du plancher naturel pour des courbes variables ; 1 MS conditionnel absent. Après correction, test dans les deux orientations : 54 678 génériques + 36 948 partielles (91 456 entrées couvertes), 513 258 seuils, aucune plage ou garantie contradictoire, aucune lacune détectée parmi ces entrées exhaustivement certifiées. 170 entrées orientées restent non couvertes dans cet inventaire ciblé ; l'audit n'affirme pas une exhaustivité pour elles.

## Recette réelle

8 comparaisons A/B Chromium par saisie utilisateur (les huit cas ci-dessus y compris l'inversion). Valeurs, badges et limites améliorés uniquement selon leur preuve ; alertes stratégiques identiques. Pour la saisie concrète, le conseil d'arrière-plan peut être enrichi à des moments différents ; la comparaison à résultat identique (R9/A107654) donne 4 514 caractères HTML identiques. Trois parcours réels à 1366, 375 et 320 px : ouvrir, choisir une carte, revenir, refermer, reprendre le même historique ; zéro erreur JavaScript, pas de débordement horizontal. Migration SW réelle V92→V93 après changement de contrôleur, rechargement puis fermeture et réouverture hors-ligne : nouvelles garanties disponibles hors-ligne, deux records IDB exacts préservés, cache d'une autre application intact, conseil inchangé. Aucun test physique iPhone dans cette passe.

Rejouer les preuves depuis une copie V92 de `boundary-alerts.js` : `node build-boundary-v93.cjs <dossier V92> <sortie.js> <delta.json>` (V2/V3 et scripts du produit présents dans ce dossier), `python verify-boundary-v93.py <ancienne.js> boundary-alerts.js rank-scan-v3.bin`, `node audit_v93_boundary.cjs . <sortie.json>`. Pour la recette navigateur, préparer les dossiers `baseline-site/Maniements/` et `repo/Maniements/` et le navigateur Chromium via `CHROMIUM`; serveur local à 8765, scripts `audit_v93_browser.cjs`, `audit_v93_fixed_payload.cjs` (8767), `audit_v93_guide.cjs` (8766). La migration utilise un troisième dossier jetable `migration-site/Maniements/` et port 18771, sans modifier réellement le stockage utilisateur.
