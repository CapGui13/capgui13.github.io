# Maniements — cahier des charges et décisions produit

Ce document est la référence fonctionnelle du projet. Il conserve les décisions de conception à appliquer aux prochaines versions. Il ne remplace ni les preuves du moteur ni le [journal des versions et de déploiement](README_DEPLOIEMENT.md). Si une nouvelle décision modifie une ancienne règle, actualiser ce document plutôt que maintenir des consignes contradictoires. Les éléments en cours ne doivent pas être présentés comme achevés tant que leur recette et leur publication ne sont pas vérifiées.

Dernière révision : 28 décembre 2026.

## 1. Finalité et modèle de calcul

- Outil analytique et pédagogique pour le bridge : choisir un maniement de couleur selon un objectif de levées. Ni jeu grand public, ni simulateur de communications entre couleurs.
- Les quatre mains appartiennent à une seule couleur de 13 cartes. Les deux mains du déclarant sont connues ; les cartes adverses sont inconnues jusqu'à leur observation. Les communications extérieures sont supposées disponibles : au départ d'un nouveau pli le déclarant peut repartir de l'une ou l'autre main.
- Les résultats sont des probabilités exactes, contre une défense optimale, pondérées par les répartitions compatibles. Chaque seuil a sa propre optimisation : la meilleure probabilité d'atteindre un nombre de levées n'est pas nécessairement issue du maniement maximisant la moyenne. Ne jamais substituer du double-mort, une moyenne, un échantillonnage ou une politique choisie pour un autre seuil.
- La moyenne et les valeurs des départs restent accessibles dans les détails avancés. Distinguer une borne, un résultat non abouti et une valeur prouvée.
- Les calculs s'effectuent localement sur le navigateur, via Worker et Python/WASM. Éviter les surcoûts, services payants et dépendances externes. Préserver les données de calcul, les preuves et les caches compatibles lors d'une modification graphique ou rédactionnelle.

## 2. Objectifs et maniement de sécurité — décision du 28 décembre au soir

**Distinguer ce qui est naturellement acquis de ce qui nécessite une technique pour être garanti.**

- Calculer le plancher du jeu naturel (honneurs et longueur), avec une référence élémentaire jouant en tête et affranchissant les cartes, sans gaspiller artificiellement des honneurs. Le plancher est une garantie démontrée de cette ligne simple ; il ne doit jamais dépasser la garantie exacte du solveur. Ne pas confondre ce plancher avec le maximum garanti par une stratégie optimisée.
- Ne pas afficher un objectif inutile en deçà de ce plancher, ni un objectif impossible. Afficher tous les objectifs utiles supérieurs au plancher. Un objectif garanti à 100 % grâce à un vrai maniement doit avoir sa propre case, son explication, et son parcours pli par pli.
- Les intitulés des cases sous « Probabilités par objectif » sont simplement « 6 levées », « 5 levées », « 4 levées », etc. Mathématiquement, chaque chiffre reste une probabilité de réaliser **au moins** ce nombre de levées.
- Le tag discret **MS** (maniement de sécurité) est réservé à un objectif à 100 % au-dessus du plancher naturel. Pour une saisie générique, conserver également le badge MS lorsque la sécurité à 100 % est conditionnelle à certaines petites cartes, avec la plage clairement indiquée. Si la preuve est incomplète, ne pas annoncer une garantie absolue. Ne pas qualifier de maniement de sécurité un objectif à 5 ou 6 levées simplement parce qu'une garantie inférieure naturellement acquise est conservée.
- À probabilité égale pour un objectif supérieur, privilégier la ligne dont le minimum de levées est mieux garanti, si cela est prouvé. La présenter comme recommandée, sans tag MS sur un seuil inférieur à 100 %. Ne qualifier l'autre ligne de « moins sûre » que si une preuve établit ce risque.
- Les conditions de réussite du parcours recommandé doivent correspondre à **son propre certificat** et non à celui d'une autre ligne. La garantie inférieure n'est pas soumise aux conditions de réussite de l'objectif supérieur.
- Exemple : R9 / A107654. Le jeu en tête garantit naturellement 3 levées. 4 levées sont à 100 % avec un vrai maniement (petit vers la fourchette R-9) ; 5 à 81,96 % ; 6 à 6,78 %. Afficher donc 6, 5 et 4, la dernière avec MS. 6 levées nécessitent D et V secs du même côté. Dans l'exemple générique R9 / AXxxxx, 4 n'est à 100 % que pour les réalisations comprenant 7 **et** 6 ; ailleurs 98,04 %. Ne jamais transformer la garantie du représentant en garantie de toutes les réalisations.

## 3. Langage pédagogique

- Les conditions de réussite viennent avant l'explication du maniement. Utiliser des formulations naturelles de bridge : « Conditions : D et V placés + répartition 3/3 », « D et V secs du même côté », « faire un coup de sonde », « jouer petit vers la fourchette R-9 », « partir en forçante du Valet », « couvrir à l'économie », « renouveler l'impasse », « tirer en tête ».
- Ne pas répéter des gestes évidents (p. ex. couvrir un honneur dans une fourchette) sauf s'il existe une exception stratégique réelle. Ne pas masquer les décisions importantes, les déblocages ou les nuances d'un troisième tour.
- Formuler « Au premier tour, ... » puis séparer visuellement les tours. S'il y a plusieurs cas, présenter en lignes ou sous-listes indentées. Dire clairement si une condition se rapporte au **premier pli** ou à ce que fournit l'adversaire au pli en cours. Grouper seulement les suites ou couvertures réellement équivalentes, avec preuve.
- Ne pas citer toutes les répartitions possibles comme une condition (tautologie). Regrouper les cas équivalents, aérer les configurations détaillées, conserver l'accès aux configurations exactes si la formulation courte n'est pas possible.
- Le texte doit être projeté à partir du témoin exact de la stratégie et de ses observations légales, pas d'une intuition, d'un exemple isolé ou de conditions d'une autre stratégie. Ne jamais rendre un conseil plus certain qu'il ne l'est. Si la projection n'est pas prouvée, garder le détail vérifié et le parcours pli par pli. Les règles générales doivent aussi s'appliquer aux alternatives et au MAX, quand les observations permettent de les certifier.
- Une remarque sur une combinaison est un **cas de recette révélant une règle générale**. Chercher systématiquement les cas similaires ; éviter la liste d'exceptions par combinaison sans justification mathématique indépendante.

## 4. Cartes intermédiaires et petites cartes

- X = 10 ; x = petite carte du 2 au 7 ; - = chicane. Garder absolument la distinction entre x et X. Les exemples matérialisés avec des x doivent être identifiés comme tels.
- Comparer les réalisations compatibles pour mesurer les écarts exacts. L'alerte stratégique s'affiche seulement lorsqu'un changement des petites cartes modifie réellement le maniement optimal en plus de la probabilité (preuve de départs incompatibles ou de suites incompatibles). Un simple accroissement naturel du potentiel dû à une intermédiaire ne suffit pas.
- Tenir compte des cartes déjà précisées. Une alerte ne doit pas survivre si ses témoins sont devenus incompatibles.
- Lorsqu'un seuil devient masqué à 0 ou 100 % dans l'exemple mais ne l'est pas dans une autre réalisation compatible, donner une indication discrète du résultat possible, distincte de l'alerte stratégique. Préciser s'il s'agit d'une plage exhaustive ou seulement de valeurs constatées.
- **Garantie conditionnelle (V63)** : si un objectif affiché passe de moins de 100 % à 100 % selon les petites cartes, afficher la plage certifiée en valeur principale, en conservant le badge MS (avec précision du caractère conditionnel). Indiquer les cartes nécessaires lorsque la condition correspond exactement aux réalisations gagnantes, avec le résultat sinon. En l’absence de description simple prouvée, demander de préciser les petites cartes ; ne jamais déduire une garantie ou une condition à partir d’un échantillon incomplet. R9/AXxxxx : 98,04 à 100 %, 100 % si le 7 et le 6 sont présents en main longue. Conserver l’indication que le conseil correspond à la réalisation de calcul.
- Au 28 décembre : inventaire de 1 128 cas stratégiques confirmés (pas exhaustif), 27 320 familles à plage prouvée / 27 339 ; 2 588 seuils franchissant 0 ou 100 % documentés. Les limites de couverture ne sont pas des preuves d'absence d'effet.

## 5. Parcours pli par pli — décision du 28 décembre au soir

- L'utilisateur choisit lui-même **toutes les cartes**, y compris le premier départ, et peut commencer un pli depuis l'une des deux mains alliées (communications supposées). Ne pas préjouer automatiquement un Roi ou un autre coup.
- Chaque carte légalement jouable du déclarant est évaluée pour l'objectif sélectionné **et l'historique public actuel**. Blanc : conserve l'optimum conditionnel démontré ; rouge : le dégrade de façon prouvée ; neutre : calcul non conclu. Ne colorer aucun coup par intuition ou en supposant qu'un unique témoin optimal est l'unique ligne possible. Plusieurs coups équivalents peuvent être blancs.
- Un coup rouge reste jouable. Recalculer les possibilités et les couleurs à partir des cartes effectivement jouées, pas du parcours initial. Si l'objectif est impossible, le signaler ; ne pas promettre une garantie quand l'utilisateur s'écarte de la ligne qui la prouve.
- Cartes inconnues adverses : afficher les cartes encore possibles dans les deux mains tant que les observations le permettent. L'utilisateur choisit dans la main du défenseur actif. Une carte jouée est grisée dans la main où elle a été fournie et disparaît des possibilités de l'autre. Une chicane constatée élimine les possibilités de la main concernée. Ne jamais révéler une distribution cachée, ni attribuer arbitrairement une carte à un défenseur.
- Diagramme de table (deux mains alliées, Est, Ouest, pli en cours) ; cartes jouées grisées comme sur BBO. Supprimer la liste en double des cartes encore dehors si les cartes possibles sont déjà interactives dans les mains. Plis précédents, joueur actif, gagnant du pli, retour arrière, fermeture et réouverture, choix par objectif, légalité des actions et changement de teneur restent fonctionnels.
- Déplier dans l'objectif concerné, pas nouvelle section séparée. Responsive, pas de défilement intempestif à chaque pli. Le préchauffage ne doit pas ralentir la saisie ou annuler un calcul utile.
- Recette de référence R9/A107654, 6 levées : R, 9, A et les petites 4–7 conservent 39/575 ; 10 ne conserve pas l'objectif. Après départ du 9 et D fournie par Est, l'As est seul optimal. Quand Est défausse alors qu'Ouest détient toutes les cartes manquantes, celles-ci n'apparaissent plus possibles à Est. Ces décisions sont vérifiables contre le moteur, pas des exceptions codées en dur.

## 6. Interface, saisie, navigation et fluidité

- Identité unique Ardoise, sobre et moderne ; titre Maniements, pas de sous-titre « Analyse de couleur au bridge », pas de pictogrammes décoratifs ou de mode de design supplémentaire.
- Ordinateur : colonne de saisie et colonne de résultats. Mobile : adaptation compacte, sans défilement horizontal. Deux cases verticales sans intitulé visible « main haute/main basse ». Titre léger « Saisissez les cartes des deux mains. » sur une ligne si possible ; pas de phrase répétant que le résultat apparaît automatiquement.
- Légende centrée en italique sur deux lignes : « X = 10 / x = petite carte du 2 au 7 », « - = chicane ». Cartes manquantes centrées, grosses cartes en gras ; ligne distincte pour les petites « n petites parmi : ... ». État vide : « En attente de la saisie d'une combinaison », gris, italique, centré.
- Saisies : ne pas capitaliser automatiquement le premier caractère au niveau système ; a/r/d/v transformés en A/R/D/V automatiquement. Ne pas transformer x en X. Ranger automatiquement les cartes dans l'ordre décroissant (xAx → Axx), préserver les séparateurs valides et les IME, ne pas introduire silencieusement des cartes ou masquer des doublons/incohérences.
- Lors d'un calcul, uniquement « Calcul en cours » et barre de progression dans le bloc central. Aucun texte « préparation du moteur », estimation de temps restant ou bouton Annuler central. Interrompre les anciens calculs si saisie changée, afficher erreurs et reprises réelles après échec. Pas de sauts d'affichage inutiles.
- Retour/avance navigateur : revenir entre combinaisons valides ; pas d'entrée pour chaque caractère. À la réouverture, la dernière combinaison apparaît en grisé comme exemple de saisie.
- Garder en cache invisible les dix dernières combinaisons calculées, sans expiration programmée, dans la limite de taille. Le cache est local au navigateur et peut être purgé par lui. Ressaisir ou revenir à une combinaison restaure immédiatement les résultats complets. **Aucune liste ou menu des combinaisons récentes.** Ne pas effacer l'ancien cache pour un changement visuel ou rédactionnel.
- Comparateur de petites cartes disponible, retour à la combinaison précédente fonctionnel ; ne pas introduire de césure ou saut lors des changements de teneur. Maximum/moyenne dans les détails avancés, pas de bonus d'interface inutiles.

## 7. Méthode de modification et recette

1. Lire ce cahier des charges, le journal de versions, le dernier état de main et les tests existants. Ne pas écraser une publication plus récente.
2. Pour un problème observé, identifier la règle générale, les conditions qui justifient sa généralisation, et les contre-exemples éventuels.
3. Distinguer calcul exact, preuve, témoin, projection rédactionnelle et interface. Une modification de texte ou d'interface ne change pas les probabilités, les décisions prouvées ni les caches compatibles.
4. Tester la combinaison ayant révélé le problème, d'autres familles indépendantes, les deux orientations, x/X et chicane, les deux mains du déclarant, les objectifs garantis/non garantis/impossibles, les chemins après des observations adverses, le choix suboptimal et le retour arrière.
5. Tester l'entrée réelle dans un navigateur Worker/WASM, les largeurs 320/375/desktop, les interruptions, la reprise cache après fermeture, la mise à jour du service worker et l'ancien cache. Ne pas prétendre avoir vérifié un iPhone physique à partir d'une simple simulation de viewport.
6. Regrouper les changements cohérents. Vérifier les empreintes des fichiers, le résultat de la recette et les fichiers publics réellement servis après déploiement. Ne rien publier dont l'amélioration et l'absence de régression ne sont pas établies.
7. Actualiser ce cahier des charges lorsque les décisions changent, et le journal README lors de chaque version. Conserver les limites honnêtement, notamment les stratégies ou formulations encore non certifiées.

## 8. Suivi V62 et évolutions demandées

V61 a introduit les conditions propres aux certificats de sécurité existants ; V60, les seuils masqués à 0/100 % et le préchauffage du guide préféré ; V58, le cache visible uniquement par sa vitesse. Les nouvelles règles des sections 2 et 5 remplacent la classification antérieure des garanties et le guide qui jouait automatiquement les coups du déclarant. Recette V62 : objectifs et parcours interactif contrôlés en navigateur réel à 1280 et 320 px ; migration du cache V61 vérifiée sans appel au moteur.

À poursuivre : descriptions complètes des tours de sécurité, mutualisation des projections dans toutes les surfaces, exactitude/lisibilité des conditions des cas complexes, complétude de l'audit des effets stratégiques des petites cartes (19 plages encore non résolues dans l'inventaire précédent), tri des saisies séparées, tests physiques Safari/iPhone. Ne pas réintroduire les bonus, estimations, menus ou maquettes abandonnés.
