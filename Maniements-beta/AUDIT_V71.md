# V71 — extension des comparaisons certifiées (28 décembre 2026)

Base : V70, f6baca9ffbd3d270fd16f73b36feb2d780346c38. Le moteur, les conseils, le parcours et les données de cache restent strictement identiques.

## Résultat

| Indicateur | V70 | V71 |
|---|---:|---:|
| Courbes exactes dans l'archive | 81 130 | 81 224 |
| Familles génériques entièrement résolues sans Worker | 27 241 | 27 276 |
| Familles restantes sur le Worker | 98 | 63 |
| Saisies partiellement précisées couvertes (échantillon identique de 11 058) | 11 044 | 11 049 |
| Archive compressée chargée à la demande | 415 288 octets | 415 724 octets |

35 familles supplémentaires, soit 35,7 % des cas qui nécessitaient encore le Worker ; couverture totale 99,77 %. Les 11 058 saisies partielles ne constituent pas une énumération exhaustive.

## Preuves

29 courbes obtenues par le solveur natif exact par objectif (337 essais bornés à 3 s, 308 limites atteintes). 65 courbes supplémentaires déduites par encadrement : quand deux rangs adjacents sont échangés entre les camps, promouvoir un rang du déclarant ne peut réduire son résultat. À observation publique relabellée, la légalité et le poids des répartitions restent identiques ; les mêmes décisions conservent le gain de chaque pli ou l'améliorent. Le moteur autorise un nouveau départ de l'une ou l'autre main alliée à chaque tour, indépendamment du côté gagnant ; échanger des rangs adjacents entre les deux mains alliées conserve donc le résultat. Ce raisonnement ne vaut pas pour un jeu avec contraintes de rentrées externes.

Les chemins d'échanges adjacents relient les réalisations à des courbes déjà prouvées. Pour chaque objectif, le maximum des bornes inférieures et le minimum des bornes supérieures doivent être exactement égaux (numérateurs entiers, dénominateur 10 400 600). Une contradiction entre témoins interdit l'inférence. Huit déductions initiales ont été recalculées directement avec TargetSolver ; cinq confirmations indépendantes sur onze essais avec JointSolver, six limites. Aucune divergence sur les résultats terminés. Les 29 courbes directes et 65 preuves restantes sont archivées dans rank-scan-v2-provenance.json, vérifiables avec `python verify-rank-scan-v2.py` (566 échanges rejoués, vérification de chaque borne, tous les anciens numérateurs préservés). Les 65 preuves ne sont pas des certificats de stratégie : elles servent exclusivement aux courbes de comparaison.

## Recette

- 793 951 réalisations et 27 339 familles énumérées ; 156 257 intervalles, 76 425 effets par rang, 27 276 inversions contrôlés.
- Les objets de réponse complets des 27 241 familles déjà couvertes sont identiques, et les 81 130 courbes originales n'ont pas changé.
- 11 058 saisies partielles échantillonnées, 221 477 vérifications numériques, 11 049 inversions.
- Chromium réel PC : 35 nouvelles familles et leurs inversions, 0,381 s au total pour le lot de 70 consultations après chargement de la page, une seule requête archive et aucun chargement avant la comparaison.
- Parcours R9/AXxxxx : sélection, historique, annulation d'une carte, effacement, reprise, retour navigateur et absence de modification des mains ; plage 98,04 à 100 % préservée. Archive corrompue : repli réel sur Worker et même résultat.
- Mise à jour réelle du Service Worker V70 → V71 : reprise du résultat en 0,528 s, sans nouvel appel au moteur ; même résultat, nouvelle archive mise en cache.
- Archive versionnée, empreinte SHA-256 et taille vérifiées avant lecture. V1 conservée pour vérification et compatibilité transitoire, V2 seule chargée par le nouveau code.

Les 63 familles restantes continuent sur le chemin antérieur avec ses limites exactes. Pas de valeur inventée. Aucun test iPhone physique (reporté). Arrêt de cette campagne bornée : l'effort supplémentaire sur les cas difficiles présente un rendement faible par rapport aux gains déjà acquis.
