# V100 — conditions groupées : rangs et longueurs, sans répéter les deux côtés

## Observation utilisateur

V8 / A932, objectif 2 levées, 19,54 % : le résumé d'échec de V99 contient trois alternatives, dont deux pour le 10 quatrième ou davantage chez l'un ou l'autre adversaire. Une autre alternative fait l'intersection de trois listes de rangs et de longueur. La condition devient : « 10 au moins quatrième d’un côté ou de l’autre ; ou au moins 2 cartes en Ouest dont une seule des cartes R, D et 10 ». L'orientation inverse échange Est et Ouest. Les 24 configurations gagnantes, les pourcentages, la ligne optimale et le parcours sont inchangés.

## Généralisation certifiée

Construire les masques de position, longueur et nombre de cartes significatives à partir des répartitions intégralement énumérées par `groupedConditionWorlds`. Rechercher les prédicats « rang au moins N-ième de n'importe quel côté », « deux cartes ensemble/séparées », « deux cartes dans une même main de/au moins N cartes », ainsi que le nombre exact de cartes significatives dans une main (avec longueur). Conserver le résumé existant s'il est déjà court, si les groupes sont invalides, si le nombre de manquantes dépasse huit, ou si la nouvelle formulation ne correspond pas exactement à l'ensemble des réussites ou à son complément. Les conditions partielles anciennes ne sont jamais transformées en condition exacte sans preuve complète ; une nouvelle condition complète doit rester concise. Une nouvelle expression complète doit gagner plus de douze caractères après une pénalité de vingt caractères pour préférer, à longueur comparable, une formulation directe de réussite. Conserver intégralement les configurations détaillées, moteur, cache numérique et décisions de jeu. Aucun calcul numérique n'est modifié.

## Vérification indépendante

514 charges réelles (512 via hybride, 2 via repli exact), 168 certificats groupés distincts. 17 résumés modifiés (9 familles non orientées) : 1 766 → 1 059 caractères (−40,0 %). Chaque texte modifié interprété par un parseur Python indépendant sur 1 600 répartitions, comparé aux groupes exacts et au masque renvoyé. 732 certificats synthétiques de rangs et longueurs, 102 912 répartitions ; 102 mutations invalides refusées et 17 ordres de groupe inversés inchangés. Exemple AQJ43 / 5, 3 levées : « Échec uniquement si : R au moins cinquième d’un côté ou de l’autre », à la place de trois alternatives. Aucun nouveau résultat à partir de la seule probabilité.

Sur 168 résumés, la recherche supplémentaire finale par masques précalculés représente 136 à 248 ms cumulés en trois passages (rédaction V99 5,2 à 6,0 s), et ne s'applique pas aux conditions déjà courtes ou aux clauses ordinaires. Aucun gain du solveur revendiqué.

## Reproduction

Dossier de recette contenant `baseline-site/Maniements` (V99), `candidate-opt-site/Maniements` (V100), `migration-opt-site/Maniements` (V99 initialement), `render-corpus.jsonl`, et scripts/fixture `audit_v100_*`. Préparer les 514 cas avec `audit_v96_cases.json` et leur inverse unique, `audit_hybrid_v2.mjs` puis `audit_v96_native.py` ; les deux orientations AKQJT9875 / 6 refusées par le garde-fou hybride sont recalculées par l'action `combination`. Lancer le générateur `audit_v100_synthetic.cjs` puis `audit_v100_independent.py` et `audit_v100_mutations.cjs`. Les ports du serveur local sont 18852 pour le comparatif, 18854 pour les saisies, guide et migration. `CHROMIUM` désigne le binaire réel de recette. Pas de test sur iPhone physique.
Comparatif HTML complet en navigateur Chromium : 17/514 charges modifiées uniquement dans le paragraphe certifié de conditions ; le reste de chaque HTML est rigoureusement identique. Temps cumulés (processus exécutés en parallèle, bruit de mesure) 30,116 → 30,657 s, +1,8 %, cohérent avec le léger coût éditorial borné ; aucune revendication d’accélération.

8 recettes réelles A/B après saisie, changement de combinaison, retour : V8/A932 et inverse, DV8543/7, AV10753/4, RD1042/3, V8/A92x modifiés comme attendu ; R9/AXxxxx (MS) et ARD1032/4 inchangés. Tous les pourcentages et textes au retour identiques à leur première consultation. Trois guides à 1366/375/320 : carte, retour, fermeture/réouverture, aucun débordement ou erreur JavaScript.
Migration réelle V99→V100 après controllerchange, hors ligne après fermeture et réouverture : deux enregistrements IndexedDB exacts et cache autre app intacts, aucun message d’erreur JavaScript.
