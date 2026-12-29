# V77 — récupérer la carte de départ certifiée, sans recalcul

## Constat de la campagne nocturne

Les deux campagnes (961 teneurs, 1 375 objectifs affichés) ont
confirmé que sept objectifs, dans trois teneurs orientées, avaient
encore une indication de départ trop large, parce que la courbe
partielle historique ne transmet pas le rang de la première carte.
Il s'agit de AX63/D8 (2 et 3 levées dans les deux orientations),
et RV97/643 (1, 2 et 3 levées). Une petite carte n'est pas forcément
équivalente à une autre (p. ex. le 6 et le 3). La V76 signalait
cette limite plutôt qu'inventer un rang.

## Correction de la seule métadonnée du témoin

La réponse partielle transmet maintenant `witness_first_action`,
extraite du **même témoin** qui a déjà fourni les réponses certifiées.
Ce champ est distinct de `first_action` afin de ne pas toucher
au départage préexistant des stratégies de sécurité ; il est lu
uniquement dans la projection pédagogique. La rotation inverse
correctement son siège. Aucun changement de l'optimisation, des
règles, des fractions, des stratégies ou de leurs départages.

Pour un ancien résultat dans le cache récent, affichage immédiat
des données existantes. Un Worker isolé peut récupérer le rang
à partir du masque déjà présent dans le cache moteur, puis vérifier
la fraction, les tableaux publics et le certificat de réussite.
Aucun solveur d'optimisation ni nouveau calcul de probabilité lancé ;
pas de réinitialisation des caches et pas d'écriture du snapshot
numérique du Worker isolé. Si la preuve exacte n'est plus disponible
ou est différente, l'indication de départ non détaillé est conservée.
La récupération est interrompue en cas de saisie ou d'ouverture du
guide ; la sélection et les panneaux ouverts sont conservés.
L'attente est bornée pour éviter les vérifications infinies.

## Contrôles supplémentaires des conditions de la nuit

Une lecture indépendante (`audit_clause_and_security.cjs`) des
expressions exactes de conditions, y compris les groupes d'honneurs,
partages et positions relatives : 924 expressions sur les 71 cas
de reprise et les 961 cas nocturnes ; 60 648 allocations interprétées,
aucune divergence avec les clauses originales. 659 occurrences de
certificats de sécurité supplémentaires ont été comparées à leur
propre masque exact (531 clauses, 128 groupes, 36 328 allocations,
aucune preuve manquante ni divergence). Ces résultats complètent
les vérifications V75 et V76, et ne constituent pas une
énumération de toutes les mains théoriquement possibles.

## Vérifications du correctif de métadonnée

12 cas de comparaison native, 53 lignes dont 26 nouvelles métadonnées :
les objets de résultat sont strictement identiques après retrait du seul
champ ajouté, incluant la sécurité et ses conditions. 10 anciennes
métadonnées récupérées sur les quatre cas orientés (l'inversion de RV97/643
étant testée en plus), 20 contre-preuves rejetées (dont quatre sur les textes enrichis discordants). Durant le test
des anciens résultats, les méthodes d'optimisation ont été désactivées :
le résultat est simplement retrouvé depuis le masque prouvé. Le snapshot
numérique est identique octet pour octet.

Chrome/WASM : les dix objectifs sont récupérés dans les quatre
orientations depuis les caches V75. Aucun appel de combinaison.
Conservation du détail ouvert, de l'objectif sélectionné et de
l'affichage principal. Persistance du rang ajouté et rechargement
sans nouvelle récupération. En l'absence de preuve, maintien de
l'indication existante. Ouverture du parcours : préemption de la
récupération et reprise après fermeture. Test de la borne d'attente.

Recette intégrée : les 961 anciens payloads sont rejoués dans le navigateur sans nouvelle métadonnée ; l’intégralité des textes, objectifs, mains et mise en page est identique à V76. 12 nouvelles combinaisons en Worker/WASM, guide, historisation, pertes, effacement et repli exact du comparateur après corruption simulée de son archive passent. V76 → V77 : rappel en 0,99 s du résultat AX63/D8 déjà en cache, sans requête de combinaison ; la métadonnée de départ est récupérée silencieusement ensuite.

Les calculs neufs des variantes ciblées transmettent la métadonnée sans attente supplémentaire : AX63/D8 commence précisément par le 3 vers la Dame, RV97/643 par le 6 vers le jeu de fourchettes, et la rotation du siège est correcte. Aucun moteur de résolution modifié.
