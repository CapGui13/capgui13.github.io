# V91 — Ne plus transporter les snapshots numériques des Workers jetables

## Diagnostic

V90 lançait un Worker indépendant, préemptible, pour les petites cartes ou la rédaction de sécurité. Ce Worker envoyait à chaque avancement et à la fin une copie sérialisée de son cache numérique, que l'interface jetait volontairement ; il recevait aussi la copie du cache principal pour une simple projection d'un certificat de sécurité déjà fourni. Aucune de ces copies de retour n'était enregistrée. Pour les petits calculs de fond, aucun indicateur d'avancement n'utilisait le champ mémorisé par l'interface.

## Modification limitée au transport

- Pour la projection de sécurité seule (aucune métadonnée de départ historique à restaurer), ne pas envoyer le snapshot numérique initial : le certificat et les mains suffisent. Si une ancienne preuve doit être récupérée, ou si les petites cartes sont comparées, le snapshot initial complet est toujours transmis.
- Les Workers jetables ne sérialisent ni ne renvoient de snapshot final. Le comparateur invisible n'envoie plus de progression inutile. Une progression optionnelle explicitement demandée reste possible, mais sans renvoyer le snapshot à l'interface.
- Le Worker principal garde son protocole intégral, sa progression et sa persistance. Ne pas modifier le moteur Python, ses poids, ses budgets, ses certificats, ses clés ou son cache.
- Les annulations et reprises restent identiques. Les Workers restent indépendants et sont terminés à chaque fin ou interruption. Pas de nouveau délai de lancement, ni de travail simultané imposé à la saisie.

## Recette quantitative

Vrai Chromium et Pyodide/WASM, cache de départ généré par 82 requêtes de combinaison acceptées avec preuves Rust, 365 097 octets UTF-8. Ce n'est pas un cache artificiellement gonflé. Même snapshot donné aux deux versions, appels via les fonctions réelles du transport. Comparaison exacte des réponses JSON et du statut :

- 4 projections de sécurité seules, 2 récupérations mixtes ou historiques : 8 plans et 4 métadonnées de départ identiques. 3 650 970 octets de snapshot transféré en moins, dupliqués entre page et Worker.
- 3 comparaisons de petites cartes exhaustives (D4/98753x, R9/A10765x, AR10987/x) : mêmes courbes, exemples, comptages et effets. Snapshot entrant conservé ; 3 290 419 octets de snapshot de retour évités. 6 messages de progression invisible éliminés.
- Total : 8 766 874 → 1 825 485 octets de copies de snapshot pour ces neuf tâches (−79,2 %). Aucune réduction de trafic Internet revendiquée : il s'agit de transferts locaux entre page et Worker. Les charges utiles des résultats restent identiques.
- Dans chacune des deux recettes, un calcul principal ultérieur renvoie exactement le même résultat et un snapshot numérique normal. Aucun incident JavaScript.

Les durées observées varient avec l'initialisation Pyodide et la charge du poste : médianes de six enrichissements 4,17 → 3,75 s, trois comparaisons 4,28 → 4,26 s. Ces quelques essais ne suffisent pas à établir une accélération perceptible et reproductible sur tous les appareils. Le gain structurel vérifié est celui des copies et sérialisations supprimées. Le gros cas AR9x/Xxx forcé à passer par le repli Python a été interrompu pendant la première recette : il utilise normalement le raccourci V90 et ne constitue pas un résultat de comparaison V91.

## Recette utilisateur

Sur 1366, 375 et 320 px : ouverture du parcours pendant l'enrichissement interrompt le Worker jetable ; fermeture du parcours relance puis enrichit réellement le texte de sécurité ; nouvelle saisie interrompt le chantier de l'ancienne combinaison ; le badge de sécurité conditionnelle du nouveau résultat reste intact. 3/3.

Sur un viewport 375 px : forçage du repli du comparateur pour D4/98753x, ouverture du guide pendant le calcul, annulation puis reprise à la fermeture. Les 2 réalisations sont calculées, les mains saisies sont conservées et les changements d'objectif réutilisent le calcul ; le résumé invariant reste vide. Pas de changement d'interface visible introduit.

Migration réelle V90→V91 après controllerchange, onglet fermé et rouvert hors-ligne : nouveau cache statique, ancien cache de cette application retiré, 2 enregistrements IndexedDB identiques et cache d'une autre application intact. Texte rendu identique, aucune erreur JavaScript. Recette des parcours V87 : 18 combinaisons / tailles, 176/180 retours et rejeux sans nouveau Worker, 48/48 dans les modes spéciaux sécurité, places vacantes et moyenne. Aucun test physique d'iPhone revendiqué.

## Reproduire

Depuis Maniements/ :
```
node audit_hybrid_v2.mjs > /tmp/v91-seeds.jsonl
python audit_v91_fixture.py /tmp/v91-seeds.jsonl /tmp/v91-fixture.json
```
Pour audit_v91_disposable.cjs, renseigner FIXTURE (JSON ci-dessus), BASELINE_URL, CANDIDATE_URL et CHROMIUM ; servir les deux copies sous le même serveur avec une page /blank.html (HTML minimal). META_ONLY=1 et SCAN_ONLY=1 permettent de séparer les deux recettes. Les certificats obtenus peuvent dépendre des budgets de calcul du poste ; les tests ne prétendent pas tirer de conclusion d'une réponse partielle.
Pour audit_v91_preemption.cjs et audit_v91_scan_ui.cjs, fournir MANIEMENTS_URL et CHROMIUM. La recette de migration attend repo/Maniements/ (V91) et migration-site/Maniements/ (V90), cette dernière servie à 127.0.0.1:18763.
