# V80 — Places vacantes et simplification exacte des conseils

## Modèle mathématique, séparé du calcul par défaut

L'utilisateur renseigne les nombres de cartes extérieures déjà localisées **avec certitude** chez Ouest et Est. Si (w,e) sont les places restantes (13 moins les cartes connues), (m) les cartes manquantes de la couleur et (k) le nombre de ces cartes chez Ouest, **chaque affectation individuelle** reçoit le poids entier
( {w+e-m \choose w-k} ), nul si elle est impossible. Le dénominateur est ( {w+e \choose w} ), et l'identité de Vandermonde garantit la normalisation. Les poids sont appliqués par nombre de cartes et les affectations impossibles exclues des états publics. Le cas 13/13 est strictement le modèle normal. La rotation inverse également les deux nombres de places. Aucun placement de carte ou renseignement incertain à partir d'une enchère n'est inventé.

Analyse facultative d'un objectif dans les détails avancés : pourcentage sans renseignement et avec renseignement, probabilités par départ, meilleures cartes prouvées. Les cellules inachevées sont indiquées « — », sans présenter de valeurs estimées. Calcul exact borné, avec frontières puis repli sur la méthode de faisabilité existante si nécessaire. Petit cache en mémoire distinct ; pas de modification des archives à priori ou récents résultats. Saisie et guide peuvent préempter la tâche. Pour les x, l'analyse est celle de la teneur concrète de référence ; ne pas supposer que toutes les réalisations ont la même probabilité conditionnelle. Le guide lancé depuis ce tableau a son propre état, ses observations légales et son cache de reprise, et rappelle les places vacantes. Le guide normal garde les hypothèses initiales. Pas de modification du régime de communications (toujours illimitées).

### Recette

- 392 jeux de petites places abstraites énumérés indépendamment, tous les poids exacts concordent.
- 12 scénarios pour trois combinaisons concrètes, les deux orientations pour chaque scénario, toutes les valeurs par départ comparées à une frontière indépendante ; toutes concordent. 13/13 identique à V79. Cas limite : zéro place chez un adversaire, seules les répartitions compatibles sont disponibles, carte impossible refusée ; valeurs négatives, trop grandes, non entières ou capacité insuffisante refusées.
- R9/A107654, 5 levées : 81,96 % sans information ; 80,88 % avec 7/11 ou 11/7 places. Mais le départ du Roi, encore optimal pour 7/11, ne vaut plus que 76,39 % pour 11/7. Le départ d'une petite de la longue reste à 80,88 %. A976/D543 : pour 2 levées, 97,17 % sans information, 99,10 % avec 11/7 places.
- RX3/52, 1 levée, 7/11 places : 48,33 % (1183/2448), 255 affectations possibles, départs tous exacts, repli faisabilité terminé en environ 18 s en natif.
- Chromium/WASM 1366 et 320 : formulaire, valeurs, survol et couleurs, parcours conditionnel à 80,88 %, puis retour au parcours normal à 81,96 %, restauration et refus de contraintes impossibles. Aucune modification des mains, aucun débordement horizontal du document.

## Corrections de rédaction et nouvelle famille de jeux certifiés

Le retour utilisateur A9xx/Dxxx a révélé une présentation inutilement compliquée.

1. Pour les certificats en clauses qui couvrent tout sauf une seule répartition, afficher directement l'échec précis, quand la courte comporte au plus trois cartes. 82 occurrences sur le corpus déjà audité : lecture indépendante 924 expressions, 60 648 répartitions, aucune divergence ; 659 certificats supplémentaires de sécurité contrôlés, 36 328 répartitions, aucun manque.
2. Pour les listes décisionnelles du deuxième tour, choisir éventuellement une couverture disjointe exacte plus courte, notamment honneur tombé avec petite carte ou défausse. Les 532 anciennes projections (3 638 réponses au premier pli et 21 668 départs au deuxième) ont été contrôlées indépendamment ; 1 596 contre-preuves altérées rejetées. A9xx/Dxxx, 3 levées : cinq branches deviennent trois.
3. Politique pédagogique « petit vers la Dame, si elle est prise du Roi, petit vers la fourchette A-intermédiaire ; sinon encaisser les honneurs maîtres ». Énumération des observations légales des deux premiers tours, continuation restante certifiée. **240 combinaisons concrètes** (60 pour chacune de quatre familles A8xx, A9xx, A10xx, AVxx face à Dxxx). A8xx : optimum 85/92 (92,39 %), échec R sec derrière la Dame ou R,V,10,9 ensemble derrière la Dame. A9xx : optimum 447/460 (97,17 %), seul R sec mal placé. AVxx : 100 %. A10xx : template 447/460 seulement alors que 100 % est possible ; **exclu** de la règle. Vérification des répartitions d'échec pour toutes les réalisations, inversion par symétrie des mains. Le guide libre continue de calculer les meilleurs coups à partir des observations. La nouvelle ligne présente ses propres conditions, pas les conditions d'un autre témoin choisi par le solveur.

Les fonctions numériques originales et la branche normale du calcul sont préservées. Les scripts `audit_v80.py`, `audit_fork_safety.py` et les audits de projection reproduisent les contrôles.

## Non-régression et déploiement

- Relecture navigateur de 961 anciennes réponses exactes : mêmes objectifs, mêmes probabilités, mêmes mains et aucune régression de largeur. 117 rendus pédagogiques modifiés (15 plus longs, notamment lorsque la précision l'exige). Ce contrôle ne remplace pas l'audit indépendant des certificats évoqué plus haut.
- Migration réelle du service worker V79 vers V80 : résultat exact en cache restauré en environ 1,51 s sans recalcul de combinaison ; preuve de sécurité conservée.
- Tests Chromium sur ordinateur et largeur 320 px ; pas de test physique Safari dans cette recette.
