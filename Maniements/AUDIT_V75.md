# V75 — correction de l'ancienne voie de projection des conseils

## Problème reproduit

Reproduction native et dans Chromium/WASM de RV9x / xx (exemple RV97 / 65).
La courbe exacte donne 0,89 %, 34,01 % et 88,27 % pour 3, 2 et 1 levée.
Pour 3 levées, l'ancien texte « répartition 4/3 » omet l'information
déterminante : A, D et 10 seuls en Ouest (l'autre main détient 8, 4, 3 et 2).
Le certificat contient effectivement une seule attribution gagnante. Pour
1 et 2 levées, les conseils étaient pratiquement identiques alors que les
tableaux de réponses exacts diffèrent, notamment si le premier adverse joue
le 8 (9 pour une levée, Valet pour deux).

Le défaut n'était pas lié au cache obsolète du navigateur : reproduit
sur une session vierge avec le code V74. Il existe deux formes de
résultats du calcul, dont une voie partielle portant des probabilités
exactes et des réponses structurées, mais souvent sans `first_action`
ou formulation `target_policy`. L'audit V74 n'avait pas couvert
correctement cette branche, ni toutes les anciennes formulations
de la voie complète.

## Recette élargie

71 combinaisons calculées en natif (familles classiques, cas de recette
historique, cas utilisateur et rotations, petites cartes explicites
ou génériques, chicanes et échantillon déterministe diversifié).
52 réponses complètes, 19 partielles, 123 objectifs intermédiaires
non triviaux effectivement calculés. Tous possèdent la table des
premières réponses ; 43 n'ont pas de `first_action`, 72 utilisent
le format pédagogique ancien (37 partiels et 35 complets).
42 objectifs utilisent les configurations groupées, dont 36 partiels
et 6 complets. Ces chiffres décrivent la recette, pas l'intégralité
des combinaisons possibles.

Le correctif doit être cache-compatible et ne modifie aucun résultat
du moteur. Un résultat partiel n'est pas assimilé à une probabilité
approximative lorsque le seuil est effectivement certifié.

## Conditions groupées

Reconstitution et contrôle des attributions gagnantes. Une phrase
exacte doit reproduire l'ensemble du certificat ; une phrase d'échec
doit reproduire son complément. Si aucune expression courte ne convient,
la condition est explicitement nécessaire/non suffisante ou suffisante
parmi d'autres. Le détail exhaustif est maintenu.

Sur les 36 certificats uniques (42 occurrences) de la recette : 19
conditions de réussite exactes, 10 compléments d'échec exacts, 2 conditions
nécessaires et 5 suffisantes. 4 384 allocations contrôlées ; 81 clauses
existantes inchangées ; 108 entrées corrompues rejetées.

RV97/65 : 3 levées, A, D et 10 secs en Ouest. Pour 2 levées, le certificat
se décrit par trois alternatives exactes : A et D placés, ou au plus
3 cartes en Ouest dont 10 et (A ou D), ou 2 cartes en Ouest dont 8 et
(D ou 10). Pour une levée, l'expression d'échec est le complément exact
des 112 attributions gagnantes ; toutes les conditions sont disponibles.

Vérification indépendante du texte français par relecture algorithmique :
42 occurrences et 5 152 interprétations d'allocations concordantes.
11 essais Chromium/WASM (9 ordinateur et 2 petits viewports) ; valeurs,
rotations, conditions de sécurité et mise en page préservées.

## Conseils des résultats anciens (complets et partiels)

Les réponses structurées du premier pli sont la référence, y compris
pour les anciens payloads mis en cache. Déduire l'origine du départ
seulement lorsqu'elle est unique ; récupérer un rang de départ précis
uniquement si le témoin et la table des départs suivants le déterminent.
Vérifier la correspondance de chaque proposition de fourchette et de
ses exceptions avec l'ensemble des réponses. Si une réponse nécessite
une distinction (p. ex. 8 intercalé), l'afficher explicitement.

Pour le second tour, reconstruire toutes les observations publiques
et le départ certifié ; ne pas inventer les cartes à fournir. Privilégier
une condition courte couvrant les configurations gagnantes démontrées,
puis proposer les autres départs exacts dans les détails repliés.
Les anciennes continuations partielles ne sont pas assimilées à un
plan complet. Une preuve absente demeure une limite de la rédaction.

72/72 anciennes lignes du corpus traitées, 504 premières observations
contrôlées, 72 tables de départ au second tour. RV9x/xx, exemple RV97/65 :
- 3 : double fourchette R-V-9, couverture économique et petite carte
  sur petit ou chicane ; repartir de la petite carte restante dans les
  configurations gagnantes (12 observations prouvées).
- 2 : fourchette R-V, réponse avec le Valet si le 8 est intercalé ;
  suite et alternatives certifiées distinctes.
- 1 : fourchette R-V avec exception explicite de la couverture du 8
  par le 9 ; suite distincte.
Les réponses au second pli qui ne figurent pas dans la table des
départs restent dans le parcours interactif.

12 parcours Chromium incluant 4 orientations/saisies RV9 et les
cas historiques. Recette intégrée de 71 payloads réels réinjectés via
le rendu du navigateur : objectifs, badges, mains, commandes et
absence de débordement identiques. Médiane de rendu 0,021 → 0,049 s
sur la machine de test (mesure non isolée du travail concurrent).
V74 → V75 : rappel d'un résultat partiel mis en cache, sans recalcul,
en 0,866 s, avec les trois textes nouvellement affichés et les
pourcentages inchangés. Aucun changement de moteur, d'archive ni de
format de cache. Safari/iPhone physique non testé.

Preuve indépendante du texte réellement émis : 504 premières réponses
et 3 098 départs du second pli ; 7 aperçus couvrant toutes les
observations gagnantes et 38 autres aperçus avec au moins une observation
gagnante. 216 mutations (table incomplète/contradictoire) rejetées.
Cinq conseils riches partiels ont retrouvé un premier départ unique.
