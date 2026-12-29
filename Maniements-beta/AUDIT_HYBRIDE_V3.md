# Bêta hybride 3 — le temps du conseil complet

La bêta 2 recalculait parfois une recherche éditoriale coûteuse, même après certification des probabilités. Nouvelle recherche de listes de décisions : borne par nombre d’actions distinctes, profondeur minimale d’abord, et élimination des règles dominées (même action, couverture incluse, libellé au moins aussi long). Les règles restantes sont toujours prouvées sur les mêmes historiques publics. Le moteur de levées n’est pas modifié.

## Maniements de sécurité

En cas de masque Rust optimal incompatible avec le seuil inférieur maximal, la bêta 3 recherche un autre masque de même score sous la contrainte de sécurité. Seuls les départs dont la table exacte atteint le score supérieur et garantit le seuil inférieur sont admissibles ; pour chacun, la faisabilité conjointe est testée. Les conflits projetés sur les mondes du seuil supérieur donnent une couverture pondérée exacte : si son score maximal est déjà inférieur au score optimal Rust, le seuil est impossible avec cet objectif. Alors seulement on teste une garantie inférieure. Les permutations de petites cartes manquantes équivalentes restent des symétries puisque la contrainte inférieure couvre tous les mondes. Le guide et les conditions du maniement recommandé utilisent son propre certificat. Un délai de 1,6 s borne le rendu ; jusqu’à 0,8 s additionnelle est accordée seulement à une preuve conjointe de sécurité non résolue après le rendu. En cas de preuve incomplète, repli intégral sur V82. Aucun résultat de cette tentative n’est conservé.

Les trois cas auparavant bloqués retrouvent exactement les garanties de V82 : RV832 / 107, 4 et 3 levées avec garanties 2 et 1 ; AD86432 / 107, 7 et 6 levées avec garantie 4 ; R9 / A107654, 6 et 5 levées avec garanties 3 et 4. Sur le dernier, la ligne optimale pour cinq conserve bien quatre levées, avec le départ de la petite carte vers R-9.

## Départs

Rust calcule déjà les scores de chaque départ. Vérifier la partition des cartes légales, les valeurs entières, le maximum par objectif, et la monotonie ; conserver ensuite ces scores exacts avec la réponse. Les afficher automatiquement dans Détails avancés en laissant le calcul facultatif des moyennes par départ. Le guide interactif demeure celui de V82. Le calcul de moyenne ne déduit jamais une moyenne en additionnant des objectifs indépendants.

## Recette et limites

- 183 combinaisons / 983 objectifs de référence : 182 acceptées en natif, 1 cas trivial directement traité par V82 ; 170 réponses communes exactement identiques avant/après, hors nouvelle table des départs. Les 12 nouveaux cas rapides comparés un par un au moteur V82 : valeurs et garanties identiques. Médiane rédaction/calcul de 111 à 61 ms sur les 170 cas communs dans cette campagne native (hors Rust). 12 charges corrompues rejetées sans cache.
- 7 758 cellules de probabilités par départ fournies ; 986 vérifications indépendantes via le solveur de départ Python, 0 écart, et 19 guides de sécurité contrôlés sur 25 cas ciblés. Cache restauré et reprise de la table des moyennes vérifiés.
- Runtime Python/WASM (Node), 21 cas comprenant volontairement les cas lents de la bêta 2 : médiane complète 2 706 → 583 ms avant le dernier ajustement de budget sécurité, 17/21 améliorés ; 21/21 mêmes probabilités et garanties. Le sous-groupe des 12 anciens replis passe de 5 373 à 854 ms en médiane. Le cas RV832 / 107, repris en runtime frais après l’ajustement, produit les deux garanties correctes en 1,50 s (hors Rust). Ces mesures à chaud et sur un corpus biaisé vers les cas lents ne sont pas un temps absolu garanti pour chaque utilisateur ; le repli demeure disponible. Données brutes : `audit_hybrid_v3_wasm.json`.
- Codes beta-only, aucun fichier de `/Maniements/` modifié. Pas de test physique Safari.

Reproduction : `node audit_hybrid_v2.mjs > /tmp/maniements-rust-masks.jsonl`, `python audit_hybrid_v2.py /tmp/maniements-rust-masks.jsonl`, `python audit_hybrid_v3_api.py /tmp/maniements-rust-masks.jsonl`.
