# V83 — passage du moteur hybride en production

29 décembre 2026. La bêta 3 (commit c0129290) a été testée par GC, puis la publication normale a été autorisée. Référence antérieure : V82 (bc774e63). La version bêta est conservée, sans modifier son périmètre ni effacer ses données.

## Intégration
- Même solveur Rust/WASM et mêmes mécanismes de certification, rédaction et repli qu'en bêta 3 ; aucun serveur, aucune dépense supplémentaire. Licence Apache-2.0 et licences tierces incluses.
- Titre et manifeste normaux, clé de dernière saisie et base IndexedDB de V82 inchangées ; version du cache statique mise à jour et limitée au scope normal. 26 ressources de préchargement local vérifiées.
- Probabilités exactes par objectif et départ ; moyenne exacte sur demande, jamais obtenue en additionnant des objectifs indépendants.

## Recette
- Corpus de référence : 183 combinaisons / 983 objectifs ; 182 certificats hybrides reconstruits à nouveau, un cas trivial par le moteur historique ; 12 charges corrompues rejetées sans écrire de cache.
- Corpus indépendant de 93 combinaisons (5–11 cartes, orientations inverses, déterministe, 533 objectifs) comparé directement à V82. 532 résultats conclus V82 identiques, un objectif V82 non conclu résolu avec Rust ; 86 cas hybrides acceptés, 7 retours au moteur historique ou cas triviaux. Aucun affaiblissement de garantie constaté ; une garantie additionnelle certifiée par le solveur V82. Restauration des anciennes preuves et rotation contrôlées dans les 93 cas. Les budgets temporels peuvent faire varier le recours au moteur historique.
- 873 scores de départ vérifiés indépendamment en plus ; une branche indépendante non conclue dans le budget de la recette, aucune valeur différente. 15 guides de sécurité, cache restauré et moyenne par départ contrôlés.
- 182 rendus : 394 contrôles du texte du premier tour, 2 248 du deuxième, 154 clauses sur 9 048 mondes sans erreur, 113 certificats de sécurité sur 4 472 mondes, 32 groupes sur 3 680 allocations ; tests de mutation compris. V78/V79/V80 : guide conditionnel, comparaisons de départ, places vacantes et validation des entrées passent.
- Chrome sur la bêta 3 : R9 / AXxxxx, 6,78 %, 81,96 %, MS 98,04–100 % ; choix des deux mains, carte adverse grisée du côté opposé, historique, fermeture/réouverture, retour d'une carte et effacement fonctionnent. Entraînement manuel Safari non réalisé.
- Performance de la bêta 3 : médiane complète ciblée WASM à chaud de 2,7 s à 0,58 s sur 21 cas (voir AUDIT_HYBRIDE_V3.md). Pas une garantie de durée pour chaque appareil ou chaque combinaison.

Reproduction :
```
node audit_hybrid_v2.mjs > /tmp/reference-masks.jsonl
python audit_hybrid_v2.py /tmp/reference-masks.jsonl
python audit_hybrid_v3_api.py /tmp/reference-masks.jsonl
node audit_hybrid_v2.mjs audit_v83_cases.json > /tmp/independent-masks.jsonl
python audit_v83_promotion.py /chemin/vers/V82/engine.py /tmp/independent-masks.jsonl
```
