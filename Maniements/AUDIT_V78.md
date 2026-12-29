# V78 — Parcours de sécurité et détails avancés

## Déclencheur : vérification comme joueur

Après la V77, une nouvelle lecture des résultats et deux essais de navigateur ont identifié des omissions distinctes :

- D9 / V87532, objectif 4 levées : 53,13 % et un maniement recommandé qui garantit 3 levées. Le bouton du parcours recommandé ouvrait en réalité l'optimisation ordinaire de 4 levées. Les 7 et 8 étaient blancs (611/1150), mais leur meilleure probabilité d'atteindre 3 levées n'était que 221/230. Sur le corpus de 961 combinaisons de V76, 17 combinaisons / 21 objectifs / 44 départs présentent cette divergence prouvée.
- RV97 / 643, résultat partiel : après calcul de la moyenne (807/460, soit 1,754), aucun tableau des départs n'était proposé. 77 des 961 réponses du corpus étaient partielles.

Les probabilités principales et les certificats déjà produits sont conservés sans recalcul imposé. Les nouveaux calculs sont attachés uniquement à la consultation du parcours de sécurité ou des détails avancés.

## Correction des parcours recommandés

Le transport inclut désormais le mode sécurité ; le préchauffage du guide sépare les deux modes. Dans un état public donné, les choix du guide recommandé sont comparés au certificat à deux seuils déjà fourni. Le masque est restreint aux seules répartitions compatibles avec les cartes observées, et décalé à chaque levée gagnée. Lorsque la preuve conjointe existe, une continuation qui la conserve est blanche. Une perte de garantie inférieure constatée est rouge, même si la probabilité de l'objectif supérieur est identique. Lorsqu'une continuation ne peut plus atteindre le poids du masque de l'objectif supérieur requis, elle est également rouge, avec la perte numérique certifiée. Un échec du témoin seul ne suffit pas à démontrer l'impossibilité d'une autre politique optimale : le choix reste neutre. Lorsque la garantie est acquise ou perdue, l'indication de statut explique que les couleurs portent désormais sur l'objectif supérieur.

Recette indépendante : 21 objectifs et rotations, 88 départs dangereux rouges ; les départs certifiés restent blancs. D9/V87532 : 7 et 8 rouges avec « Perd la garantie de 3 levées », 2/3/5 blancs, 9 et D rouges pour perte de probabilité de l'objectif. Le survol de la Dame annonce une perte de 6,78 points. Le parcours ordinaire reste exactement inchangé. Quatre parcours complets de 24 cartes, dans les deux orientations et deux suites adverses, gagnent 4 levées en conservant la garantie. Chromium/WASM : choix rouge libre, perte signalée, fermeture/réouverture, retour et effacement, retour au mode ordinaire. Ancienne preuve conservée, absence de preuve signalée sans recalcul forcé.

## Détails avancés à la demande

Les probabilités sont calculées pour chaque départ fixé, via les méthodes exactes préexistantes (frontières, faisabilité par objectif, moyenne conjointe). Les cartes équivalentes réutilisent leurs résultats. Le calcul est borné et réparti entre les départs ; les cellules inachevées restent « — », jamais estimées. Les résultats exacts sont transmis progressivement et mémorisés sous une clé distincte. L'ouverture du parcours préempte le travail optionnel. Aucune modification du chemin principal ni des tableaux déjà complets.

Comparaison indépendante de 136 cellules exactes avec le guide de V77, 136 concordances (6 combinaisons orientées). Pour RV97/643 : 7 départs × 4 colonnes, valeurs exactes, 3/4/6 en main basse ex æquo. Inversion des mains et réemploi instantané de la preuve en mémoire. RX3/52 : les 5 départs sont résolus dans le budget de la recette native ; AV93/6 : les cellules demandées sont exactes. Les limites de temps sur d'autres combinaisons peuvent laisser des cellules non prouvées.

## Intégration et non-régression

La définition AST des fonctions des solveurs numériques de V77 (TargetSolver, JointSolver, FrontierSolver) est strictement inchangée. Les seuls ajouts sont les deux projections de consultation dans Dictionary et la distribution des appels. Les 12 combinaisons de recette réelle de V77 sont rejouées en Chromium/WASM (dont RV9x/xx, R9/AXxxxx, inversions et chicane), avec succès. Table à 320 px sans débordement horizontal de la page. Préemption de la comparaison des départs par ouverture du guide, reprise avec tableau exact. Migration Service Worker V77 → V78 : rappel de D9/V87532 en 1,173 s, zéro nouvelle requête de combinaison, sécurité correctement évaluée depuis la preuve conservée. Le script autonome `audit_v78.py` reproduit les deux cas dans les deux orientations, avec 56 cellules exactes vérifiées. Recette sur iPhone réel : V77 confirmée par le responsable produit ; V78 vérifiée au viewport étroit, pas encore sur un iPhone physique.

Dernière recette : 961 réponses exactes de la campagne nocturne (anciennes caches V77) rejouées sur les deux versions. Intégralité des intitulés, valeurs, conditions et conseils principaux, teneurs et absence de débordement identique. Ce corpus ne constitue pas un test exhaustif de toutes les mains théoriques. Aucun changement d'archive ni de version de cache numérique.
