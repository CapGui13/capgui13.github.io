# Comparatif de moteurs libres — recherche, aucune mise en production

## Candidats
- **suit-combination** (Rust, Apache-2.0), https://github.com/jdh8/suit-combination, commit ed338dd7d3fc913bcd8dbdb1bcf00748aa89c78e. Interface publique https://jdh8.github.io/suit-combination/. Le moteur retourne une preuve par allocation compressée, un arbre de stratégie, les valeurs par départ, les contraintes de places, de répartition, de communications et les comparaisons MP/IMP. Le dernier code ne fournit pas directement la moyenne maximisée ; le jeu interactif amont automatise la défense, contrairement à notre parcours où toutes les cartes sont choisies par le joueur.
- **SuitC** (C, MIT), https://github.com/ThorvaldAagaard/SuitC, commit 1eb10abdd7bc2f6cefa6012e44caa9e3de0d68f9. Outil établi, notamment utilisé par BEN. Calcule objectifs, moyenne, arbre de jeu, places et autres contraintes. Pour respecter la limite mémoire, compilation avec les tailles de pools réduites recommandées par sa documentation (NNODES 8M, NINDICES 10M, NQUIRKS 3M, aucun cut-off ni approximation).
- Notre référence V81/V82 : Python/WASM, calculs numériques, conditions, parcours libre, comparateur de x et preuve de sécurité à deux seuils. Les conditions d'utilisation de BridgeTricks interdisent son exploitation dans un produit concurrent sans accord ; aucun code, résultat ou service BridgeTricks n'a été utilisé pour ce benchmark.

## Résultats
Échantillon stratifié de 180 teneurs concrètes différentes, 30 par longueur totale de 5 à 10, choisi avec graine fixe sur les 961 résultats de référence. Les fichiers de résultats contiennent les cas exacts pour la reproduction. 967 probabilités : concordance de chacun des trois exécutables (Rust natif, Rust WASM publié et reconstruit localement, SuitC). 7 489 valeurs de départ comparables concordent également pour les deux versions WASM. 173 moyennes de référence concordent avec SuitC (arrondi à quatre décimales).
 
Médianes de traitement sur la campagne (mesure native en processus séparés, non strictement comparable en charge) :
- Rust natif : 18,56 ms ; WASM publié : 117,42 ms ; WASM reconstruit : 150,28 ms.
- SuitC : 43,14 ms incluant lancement du processus.

Test navigateur Chromium, 30 autres tirages dans cet échantillon, même navigateur et moteur déjà chargé, temps jusqu'à réponse numérique : V81 1 025,45 ms médiane vs Rust publié 26,30 ms ; ratio des médianes 38,99. Les 159 objectifs concordent ; la comparaison n'est pas celle de deux interfaces complètes, car V81 produit aussi des preuves de rédaction et parfois la moyenne. Aucun test physique mobile.

Places vacantes : 15 configurations vérifiées sur R9/A107654, A976/D543 et AR97/1065, avec 13/13, 7/11, 11/7, 0/13, 13/0 ; concordance. Attention aux conventions E/O inversées selon le moteur.

Recommandation : prototype hybride avec Rust en Worker pour les probabilités, preuves/texte/guide du moteur maison en parallèle. Ne pas remplacer le moteur de production ni ses garanties sans une recette complète, notamment sécurité conjointe, navigation, moyenne et cas génériques. La charge de travail pour le texte reste un objectif distinct.
