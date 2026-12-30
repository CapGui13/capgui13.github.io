# V89 — Nommez la petite carte restante lorsqu'elle est unique

## Constat

La recette utilisateur du V88 expose des départs de deuxième tour comme « jouer petit depuis 7 » (VX984 / 76, objectif 2) ou « jouer petit depuis 4 » (D4 / 987532, objectif 2). Quand le témoin exact indique une main réduite à cette seule carte, le conseil naturel et plus court est « jouer le 7 » ou « jouer le 4 ». Il ne faut pas inventer une précision pour des petits x non précisés.

## Modification limitée à la présentation

- Dans la projection du témoin public, nommer une carte basse si la main de départ est singleton et que le rang figure dans le témoin exact. Ne pas répéter « depuis 4 » derrière « jouer le 4 ».
- Dans la table de deuxième tour, si toutes les observations du groupe prouvent que le rang de départ est l'unique carte restante de cette main, remplacer précisément « Jouer petit depuis 7. » par « Jouer le 7. ».
- Maintenir les formulations existantes dans les saisies génériques x, y compris les suites détaillées du maniement conjoint ; la matérialisation des petites cartes ne devient pas une nouvelle règle de jeu.
- Essai distinct rejeté : transformer aussi « présenter le 9/10 » en « tirer » lorsque l'intermédiaire est maître ; cela scinde parfois un groupe de réponses identiques selon que le rang est maître ou non et produit une branche rédactionnelle superflue. Pas retenu.

Aucun changement des probabilités, des politiques du moteur, des clés du cache numérique, des conditions de réussite ni des seuils de sécurité.

## Recette réalisée

- 183 combinaisons sources ; 8 772 historiques publics (racine et après le premier pli), chaque orientation réévaluée : 17 544 projections. 702 formulations modifiées (26 au départ, 676 au deuxième tour), **toutes raccourcies**, aucune règle d'exception supplémentaire ; 60 814 → 59 518 caractères pour les formulations modifiées. Interprétation indépendante du texte et des exceptions sur 3 766 réponses adverses. Les mêmes projections artificiellement marquées génériques donnent exactement le texte V88.
- 320 tables de deuxième départ (160 objectifs, deux orientations) : 40 tables comportent un singleton mieux formulé. Pour chacun des 550 historiques concernés, vérification que la carte est la seule restante dans la main de départ ; affectations et exceptions conservées. Toutes les tables marquées génériques restent identiques.
- 8 recettes A/B Chromium/WASM sur la version finale : 4 améliorées, 4 inchangées (dont x, MS conditionnel, chicane), mêmes probabilités, conditions, badges et boutons. Conditions et conseil conjoint également vérifiés en orientation inverse.
- Recette du parcours guidé existante (V87) : 18 combinaisons/largeurs, 176/180 annulations ou rejeux sans requête, charges utiles des états réutilisés identiques. Les 3 modes spéciaux sécurité, places vacantes et moyenne ont chacun 16/16 retours/rejeux réutilisés. Aucun incident JavaScript. Les temps relevés sur ce poste ne sont pas un benchmark d'accélération.
- Migration vraie V88→V89 après `controllerchange`, fermeture de l'onglet puis réouverture hors-ligne : nouveau libellé visible, 2 enregistrements exacts IndexedDB et cache d'une autre application conservés, nouveau cache statique et ancien cache de cette application retiré. Pas de test physique iPhone revendiqué.

## Reproduire

Depuis `Maniements/` :
```
git show 08d90e2306589ce7224bb435beac9e73f1fe17b3:Maniements/index.html > /tmp/maniements-v88.html
node audit_hybrid_v2.mjs > /tmp/v89-rust-seeds.jsonl
python audit_v89_singleton_inventory.py /tmp/v89-rust-seeds.jsonl > /tmp/v89-witnesses.jsonl
node audit_v89_singleton_reply.cjs /tmp/maniements-v88.html /tmp/v89-witnesses.jsonl
node audit_v89_singleton_second.cjs /tmp/maniements-v88.html /tmp/v89-witnesses.jsonl
```
Pour `audit_v89_singleton_browser.cjs`, servir deux copies distinctes V88/V89 et renseigner `BASELINE_URL`, `CANDIDATE_URL` et `CHROMIUM`. Pour les parcours, utiliser les scripts V87 avec `MANIEMENTS_URL`. La recette de migration `audit_v89_singleton_migration.cjs` attend un répertoire de travail avec `repo/Maniements/` (V89), `migration-site/Maniements/` (copie V88) servie sur 127.0.0.1:18763 et `CHROMIUM`. La mise à jour des fichiers ne vise que la copie de recette.
