# V115 — saisie clavier et historique canonique

Sur mobile, un clic sur une carte fournit son rang français canonique.
La saisie clavier, en revanche, enregistrait le texte saisi (X, K, –, etc.)
dans l'historique de l'interface, tandis que le moteur renvoyait 10, R,
chicane. Les clés des deux historiques différaient : dès la première
notation alternative, le mémo exact, l'aperçu du pli et le raccourci de
transition déclarant→défenseur étaient écartés. Le résultat numérique en
lui-même restait exact.

Normaliser la carte avant insertion dans l'historique, selon la même règle
que `observed_rank` (y compris les six tirets reconnus, chicane et les
lettres anglaises). L'interface vérifie également la légalité de la carte
parmi les choix déjà délivrés par le moteur ; une carte inconnue ou
impossible ne déclenche plus de requête et l'utilisateur peut corriger sa
saisie. Les cartes choisies au toucher, le mode ordinateur (clavier masqué),
les formules, l'archive, le solveur et la structure persistante restent
inchangés.

Cas reproductible : DV23/A45, objectif 3, As de la main basse, X en Ouest,
2 en main haute, – en Est, avec retour et rejeu de X et –. Avant : six
requêtes moteur, seulement les deux premiers états mémorisés ; après :
deux requêtes et cinq états exacts mémorisés, mêmes choix et probabilités.

Reproduction : `audit_v115_keyboard.cjs` compare sur la véritable application
les cartes cliquées de V114 aux cartes saisies de V115 ; `audit_v115_alias_parity.py`
compare la conversion à Python. `audit_v115_migration.cjs` vérifie la mise à
jour de V114 vers V115 et le fonctionnement hors ligne. Scripts à placer dans
le dossier parent de `base/Maniements`, `candidate/Maniements` et
`migration-site/Maniements`. Démarrer le serveur local aux ports 18916
et 18915 respectivement ; CHROMIUM et NODE_PATH selon l'environnement.

Validation réelle Chromium : huit scénarios A/B, 37 états exacts comparés,
320/375/1366 px, 43 variantes de saisie vérifiées contre Python, deux
notations incorrectes testées sur chaque parcours clavier. Rejeu des états
certifiés, fermeture et réouverture, orientation inverse, x, places vacantes
et maniement recommandé de sécurité. Le scénario de sécurité laisse les
états non certifiés hors mémo comme auparavant. Sous retard imposé à la
réponse, V114 effaçait le diagramme avec X ; V115 conserve et grise le 10
dans les deux mains de façon appropriée, sans permettre une nouvelle carte.
Migration V114→115 : deux anciens enregistrements intacts, cache d'une
autre application conservé, saisie X hors ligne vérifiée, zéro erreur JS.
Pas de test physique iPhone. Les deux tests supplémentaires sont
`audit_v115_pending.cjs` (port 18917) et `audit_v115_legacy_probe.cjs`
(port 18916). Les cas A/B utilisent le clic dans la référence ; le probe
historique montre spécifiquement 6 appels avant contre 2 après.
