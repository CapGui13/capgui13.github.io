# V88 — Conditions de réussite plus compactes

## Constat réel

Les 17 objectifs dont la projection Python brute ne contenait aucune suite écrite ont été rouverts dans Chromium : 14 avaient déjà une suite certifiée grâce aux projections JS ; les trois recommandations conjointes (D4/987532 objectif 4 ; D9/A76532 objectifs 4 et 5) reçoivent leur suite pédago­gique une fois l'enrichissement d'arrière-plan achevé (environ 5 secondes dans cette recette, orientations inverses incluses, 6/6). Aucun changement du moteur ni nouvelle stratégie imposée.

Une redondance distincte reste visible dans les conditions exactes. Exemple : RX97653 / 82, objectif 5, « V chez le premier adversaire ou A chez le premier adversaire ou D chez le premier adversaire ». Il suffit d'écrire « A, D ou V chez le premier adversaire ».

## Changement

Factoriser exclusivement une disjonction d'atomes de position du même côté et de même classification (placé, mal placé, côté relatif ou absolu), ou de répartitions. Les autres atomes communs doivent être strictement identiques et la seule différence doit être un atome par clause. Un groupe homogène ne remplace jamais une conjonction : le « ou » signifie au moins une des alternatives, pas toutes à la fois. Préserver les clauses qui ne peuvent pas être regroupées et ne retenir la factorisation que si la formulation est raccourcie. La logique des certificats, les scores, les styles, le moteur Python/WASM et les clés numériques ne changent pas.

Exemples :
- RX97653 / 82, 5 : « A, D ou V chez le premier adversaire » (3 clauses condensées en une).
- DV875 / 942, 3 : « répartition 3/2 + (6 ou 3 chez le dernier adversaire) » au lieu de répéter « chez le dernier adversaire ».
- ADXV9 / 542, 5 : « R placé + (répartition 3/2 ou 4/1) ».

## Recettes réalisées

- Source benchmark : 183 combinaisons transmises par `node audit_hybrid_v2.mjs`, 154 certificats en clauses exploitables. 7 formules changées (693 → 534 caractères au total). Contrôle de chaque allocation compatible à partir des atomes exacts via un parseur indépendant du formateur. 2 588 projections synthétiques modifiées couvrant sièges E/O, côtés, positions relatives/absolues, groupes de rangs et facteurs communs. Total : 166 016 allocations vérifiées. Les autres 147 formules de la campagne sont inchangées.
- Chromium/WASM réel : comparaison des 11 cas A/B, 9 formulations améliorées, dont rotations de RX97653/82 et RX653/A872 ; RXxxxxx/8x et R9/A107654 inchangés. Pour chaque objectif, mêmes pourcentages, conseils, boutons et étiquettes de sécurité. Aucune erreur JavaScript.
- Migration V87 → V88 via vrai service worker : après le changement effectif de contrôleur et la stabilisation, l'ancien cache n'est plus présent. Fermeture de l'onglet puis réouverture entièrement hors-ligne : nouveau libellé visible, 2 enregistrements IndexedDB existants préservés intégralement, base `maniements-v9-trivial-16-web` inchangée, autre cache `other-app-v1` et son contenu « intact » préservés. Un premier essai mené sans attendre le changement de contrôleur avait vu réapparaître temporairement l'ancien cache ; la recette stabilisée ne reproduit pas ce phénomène. Aucune modification du SW hormis son identifiant de cache statique.
- Aucun test physique iPhone revendiqué.

## Reproduire

Depuis `Maniements/` :
```
git show b37bb395ffc6d78b1a901f9e4442a2084fc3978c:Maniements/index.html > /tmp/maniements-v87.html
node audit_hybrid_v2.mjs > /tmp/v88-rust-seeds.jsonl
python audit_v88_condition_inventory.py /tmp/v88-rust-seeds.jsonl > /tmp/v88-conditions.jsonl
node audit_v88_condition_factor.cjs /tmp/maniements-v87.html /tmp/v88-conditions.jsonl
```
Servir deux copies séparées (V87 et V88) sur deux origines locales et lancer `audit_v88_condition_browser.cjs` en indiquant `CHROMIUM`, `BASELINE_URL`, `CANDIDATE_URL`. Pour `audit_v88_condition_migration.cjs`, partir d'un répertoire de recette contenant `repo/Maniements/` (V88) et `migration-site/Maniements/` (snapshot V87 initial), servir ce dernier sur 127.0.0.1:18759 et renseigner `CHROMIUM`. Ce test remplace uniquement index.html et sw.js de la copie de recette, jamais les fichiers de production.
