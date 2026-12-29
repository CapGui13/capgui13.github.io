# V81 — Explication des maniements de sécurité complexes

## Constat
Le bloc « Maniement recommandé » (objectif supérieur et garantie inférieure simultanés) affichait la bonne condition et le bon départ mais n'expliquait pas sa continuation. Ajouter la suite du maniement maximisant seulement l'objectif supérieur aurait été trompeur : les deux politiques peuvent différer.

## Correction générale
Le moteur de calcul, les poids, le choix des certificats et les règles de jeu restent inchangés. Une projection facultative récupère un **témoin public** du certificat conjoint déjà connu, respectant le départ et les éventuelles réponses imposées. Elle parcourt toutes les observations légales des deux premiers tours, y compris les branches où l'objectif supérieur est perdu mais où il faut encore protéger le minimum inférieur. Chaque décision est vérifiée contre la même obligation conjointe. La projection ne résout pas une nouvelle optimisation ; elle vérifie la faisabilité du certificat existant.

La rédaction récupère le départ et les réponses du premier tour (fourchette, carte précise lorsque les petites cartes ne sont pas équivalentes, exceptions), puis les départs et réponses du deuxième. Le compilateur de conditions partitionne les observations publiques, y compris les cartes du déclarant déjà jouées. Une table complexe reste dans un détail repliable ; lorsque le seul départ peut être résumé exactement, une règle courte est affichée avant ce détail. La carte et l'objectif restent les mêmes dans le parcours interactif. Les résultats anciens sans complément bénéficient d'une récupération additive bornée dans un Worker jetable ; ne pas bloquer la saisie ou le guide. En cas de délai, conserver le conseil certifié existant, non une suite inventée.

## Contrôles indépendants
- 606 certificats issus de 377 teneurs de l'ancien corpus : projection aboutie pour tous en natif.
- Les 161 objectifs réellement recommandés au-dessus du plancher naturel ont fait l'objet d'une énumération indépendante des répartitions et des coups légaux : 94 412 feuilles publiques, 366 452 chemins par répartition, obligation conjointe vérifiée par le solveur de référence V80.
- Décodeur indépendant des instructions françaises : 1 071 réponses du premier tour, 26 647 du deuxième, 6 150 observations, 104 plans directement synthétisés, 57 nécessitant le détail ; dans ces derniers, 1 306 observations également couvertes par un résumé exact des départs. 483 mutations (masque erroné, réponse ou histoire manquante) rejetées.
- Chromium : 606 tables reconnues, 161 plans recommandés réellement affichables, largeur préservée. Cas réel R9/AXxxxx (générique, mention de l’exemple conservée), D9/V87532 (garantie 3, objectif 4 à 53,13 %) et R9/A107654 inversé (garantie 4, objectif 5 à 81,96 %), ouverture du parcours recommandé. 
- Relecture navigateur des 961 anciennes réponses : objectifs, probabilités, mains, largeur et conseil avant le complément de sécurité identiques.
- Migration réelle du service worker V80 vers V81 : résultats de cache restaurés en 1,226 s sans nouvelle requête de combinaison ; preuve de sécurité et parcours préservés.
- Définitions AST de toutes les classes et fonctions numériques identiques à V80 ; seul le répartiteur web reçoit un nouveau mode de projection, sans modifier la voie de calcul principal.

## Reproduire
Générer les corpus avec `audit_render_corpus.py --campaign 1` et `--campaign 2`. Puis :
```
python audit_v81_projection.py corpus1.jsonl corpus2.jsonl --out safety_plans.json
python audit_v81_policy.py chemin/vers/engine_V80.py safety_plans.json
node audit_safety_teaching.cjs safety_plans.json
```
L'audit est une campagne ciblée, pas une preuve exhaustive de la couverture de toutes les teneurs. Les formulations du troisième tour et des suivants restent un chantier pédagogique distinct. Aucun test physique Safari dans ce lot.
