# V122 — synchronisation des détails avancés après reprise

Base V121 `2968b99c52e03ec54f6920fd36c2f425b666251b`.

Le résultat partiel et sa récupération exacts n'avaient pas la même
surface d'affichage : la reprise reconstruisait les objectifs, mais pas les
contrôles avancés. Si le premier objectif devenait prouvé après le premier
affichage, Comparer deux maniements et Places vacantes restaient absents.
Les colonnes d'une comparaison des départs déjà calculée pouvaient également
rester figées sur les seuils précédents.

V122 réconcilie uniquement les panneaux de la même génération après une
reprise. Les contrôles apparaissent lorsqu'un objectif pertinent est
prouvé ; aucun bouton sans cible légale. Une cible disparue ne laisse pas
une ancienne comparaison active. Les formulaires existants ne sont pas
recréés ; saisies, choix et résultats de la cible inchangée sont conservés.
Les dernières lignes numériques renvoyées par le moteur sont référencées
dans un WeakMap associé au panneau vivant, sans ajouter ni modifier de
fraction. La table est reconstruite pour les seuils effectivement prouvés,
sans relancer si toutes les cellules correspondantes sont déjà calculées ;
les cellules non prouvées restent des tirets, avec poursuite si nécessaire.
Le calcul en cours garde sa barre et son bouton Annuler. Le même garde de
génération, le même parcours et le certificat de moyenne V121 restent
inchangés. Aucun changement de moteur, transport, cache numérique, clé,
données, probabilités ni autre application.

## Recettes

`audit_v122_recovery_native.py` produit de véritables réponses partielles
du solveur natif sous budget volontairement très court, puis des résultats
et des départs de référence indépendants. Ce ne sont ni des fractions
inventées ni une affirmation de délai par défaut. Les scripts Chromium
injectent seulement ces réponses partielles exactes dans la recette,
puis utilisent les véritables demandes WASM pour la récupération et les
calculs optionnels. Les réponses sont retenues pour exercer précisément
l'ordre d'arrivée, jamais modifiées.

- ARV / 4 et 4 / ARV : le premier objectif de 3 levées est récupéré à 50 %.
  V121 ne propose ni comparateur ni places vacantes ; V122 les crée.
  Les départs, la comparaison et les places vacantes calculent réellement
  via WASM, avec mêmes fractions natives.
- R9 / A107654 et inverse : le seuil de 5 levées (377/460 = 81,96 %)
  est récupéré. Les colonnes de V121 restent moyenne, 4, 6 ; celles de
  V122 deviennent moyenne, 4, 5, 6 sans nouvelle demande de départs.
  Les lignes antérieures, sélection de 4 levées et données entrées sont
  conservées ; la nouvelle colonne se surligne au choix de 5, ses cinq
  ex æquo restent visibles et les places vacantes fonctionnent.
- ARD / 2 et inverse : toutes les levées deviennent naturellement
  garanties après reprise. Les objectifs disparaissent, V122 ne laisse
  aucun bouton de départ actif sans cible.
- `audit_v122_recovery_browser.cjs` : 12 passages A/B dans les deux
  orientations et formats de bureau et mobile ; réponse tardive lors du
  changement de combinaison rejetée, aucune erreur JS ni débordement horizontal.
- `audit_v122_recovery_race.cjs` : réponse réelle des départs retenue
  tandis que la reprise est livrée ; le calcul garde son indicateur et
  Annuler, puis affiche la nouvelle colonne, un seul appel de départs.
- `audit_v122_recovery_guide.cjs` : guide réel de sécurité sur 4 levées,
  une carte déjà jouée ; récupération du seuil 5 pendant le guide : même
  état, choix, historique et origine reconstruite. Pas de nouvelle partie.
- `audit_v122_recovery_migration.cjs` : cache Service Worker V121 → V122,
  IndexedDB identique avant/après, cache d'autre application intact,
  lecture hors ligne après réouverture, racine exacte 5/2 sans requête
  supplémentaire, aucune erreur JS. Le premier essai via prévisualisation
  distante n'avait pas activé le nouveau cache ; recette exacte relancée
  sur Chromium 131 local et serveur de test, réussie.
- Gardes V121 : 8/8 racines natives et 278 gardes ; V119 : 12 gardes.
- `audit_v122_mean_regression.cjs` : six paires A/B de vraies
  ouvertures du guide de moyenne, orientations inverses, x et chicane,
  moteur natif et hybride, 320/375/1366 px. Les états, choix, annulation
  et réouverture sont identiques, 0 requête de racine dans chaque version.

Pas de test physique iPhone. Les calculs peuvent naturellement donner une
réponse complète dès le premier essai ; dans ce cas aucun comportement
différent n'est recherché.

Pour reproduire : servir deux copies statiques de Maniements sous
`base/` (V121) et `candidate/` (V122) avec un serveur de recette local.
Générer le fichier de fixtures avec
`python audit_v122_recovery_native.py fixtures.json`, puis exécuter
les scripts `audit_v122_recovery_{browser,guide,race}.cjs fixtures.json`
avec `CHROMIUM` (binaire) et `AUDIT_BASE` (URL du serveur). Le script
de migration sert une troisième copie V121 sous `migration/` et
remplace uniquement index.html et sw.js par V122 ; le navigateur de
recette passe réellement hors ligne. Les fichiers de fixtures ne sont
pas incorporés à l'application.
