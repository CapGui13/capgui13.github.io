# V90 — Conditions de réussite : réunir honneurs et longueur

## Cas constatés en utilisant V89

Pour D962 / 3, objectif 1, l'application indiquait : « R chez le dernier adversaire + A troisième chez le dernier adversaire ; ou R chez le premier adversaire + A troisième chez le premier adversaire ; ou A et R secs du même côté ». Les deux premières alternatives décrivent une seule condition symétrique : A et R dans une même main de trois cartes. La troisième alternative reste inchangée.

Pour D7654 / 8, objectif 2, la seule condition est « A et R dans une même main de 3 cartes ». Ce texte est plus directement compréhensible sans distinguer arbitrairement Est et Ouest.

La nouvelle formulation groupe le rang porteur de la longueur et les positions dans cette même main ; une paire de clauses rigoureusement miroirs peut s'exprimer sans nommer le côté. Les autres positions, partages et clauses restent présents. Pour une clause non symétrique, ne retenir la nouvelle formulation que si elle est effectivement plus courte. Aucun changement de moteur, de probabilité, de certificat, de politique de jeu ou de cache numérique.

## Vérification logique

Sur l'inventaire V88 de 154 conditions certifiées : cinq formules changées, de 714 à 285 caractères. Contrôle indépendant du texte face à la disjonction logique originale sur chaque allocation des rangs manquants. 19 752 fixtures synthétiques modifiées (longueurs 2–6, rangs et sous-ensembles, positions relatives et absolues, longueurs complémentaires, clauses miroirs et mélanges avec positions et partages), 1 265 152 allocations contrôlées au total. Les clauses inchangées ne sont pas comptées comme nouvelles preuves.

10 recettes A/B réelles Chrome/WASM, dont 7 améliorations de conditions et 3 inchangées (sécurité, x, chicane). Probabilités, conseils, autres départs, badges et boutons identiques ; aucun incident JavaScript. Migration réelle V89→V90 après controllerchange, onglet fermé puis rouvert hors-ligne : nouveau texte visible, 2 enregistrements exacts IndexedDB et cache d'une autre application conservés ; ancien cache statique retiré. Parcours réel : 18 combinaisons / tailles 1366, 375 et 320 ; 175/180 retours et rejeux sans nouveau Worker, 48/48 dans les trois modes spéciaux (sécurité, places vacantes, moyenne), historique exact conservé. Pas de test physique iPhone.

## Diagnostic de latence

11 saisies en navigateur réel, V89, même session : résultats complets vérifiés après le démarrage du calcul, médiane 656 ms (609 ms sur les dix saisies suivantes), premier cas RV832/X7 4 145 ms. Tous les cas ont donné les résultats attendus, dont un repli sur la référence chaude. Pour les trois combinaisons nécessitant la rédaction conjointe en arrière-plan, le Worker optionnel a duré environ 3,0 à 3,5 s, en plus de l'attente de lancement ; toutes les demandes ont été résolues. Le profilage signale un axe possible de travail, pas une accélération démontrée ni une mesure représentative de tous les appareils. Aucun changement de performances revendiqué.

## Reproduire

Depuis Maniements/ :
```
git show ae29604d5f6d442f26f10ba5d8d52f72b5546cda:Maniements/index.html > /tmp/maniements-v89.html
node audit_hybrid_v2.mjs > /tmp/v90-seeds.jsonl
python audit_v88_condition_inventory.py /tmp/v90-seeds.jsonl > /tmp/v90-conditions.jsonl
node audit_v90_condition_lengths.cjs /tmp/maniements-v89.html /tmp/v90-conditions.jsonl
```
Utiliser BASELINE_URL, CANDIDATE_URL et CHROMIUM pour audit_v90_condition_browser.cjs (deux copies servies séparément). Le profilage V89 utilise MANIEMENTS_URL et CHROMIUM. La recette de migration attend les copies repo/Maniements (V90) et migration-site/Maniements (V89), cette dernière servie à 127.0.0.1:18763.
