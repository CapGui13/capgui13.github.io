# MANIEMENTS — déploiement et journal des versions

**Référence fonctionnelle :** [CAHIER_DES_CHARGES.md](CAHIER_DES_CHARGES.md) (décisions produit et règles de recette). Lire également [AGENTS.md](AGENTS.md) avant de modifier Maniements. Les premières sections ci-dessous décrivent le contexte historique V9 ; les décisions produit les plus récentes sont dans le cahier des charges et les entrées de version.

## Hébergement GitHub Pages

Copier le dossier `maniements/` de l'archive, sans changement des fichiers, dans la racine publiée du site (URL finale `https://capgui13.github.io/maniements/` si le site racine est utilisé, ou `https://capgui13.github.io/MANIEMENTS/` si un dépôt dédié porte ce nom). `index.html` est l'entrée. Le moteur, le Worker et tous les fichiers WASM sont référencés **relativement** au dossier : le nom de sous-répertoire importe peu. En cas de dépôt dédié, publier son contenu à la racine de Pages ; `.nojekyll` y désactive Jekyll. Dans un site existant, ne pas modifier la configuration globale sans validation.

Il ne faut pas ouvrir `index.html` en `file://`, car le navigateur protège les Workers et les fichiers WASM ; GitHub Pages fournit HTTPS et les bons types MIME. Pour une recette locale par un développeur : `python -m http.server 8000` dans le dossier parent, puis `http://127.0.0.1:8000/maniements/`. Les utilisateurs du site n'installent pas Python. Aucun backend, aucune clé, aucun compte, aucun service tiers payant.

## Intégrité / fichiers

Vérifier le manifeste `SHA256SUMS.txt` après upload, en particulier `runtime/pyodide.asm.wasm` (~10 Mo). Ne pas enlever des fichiers de `runtime/` : ils appartiennent à Pyodide 0.27.7, figé et servi sur le même domaine. Télécharger/décompresser l'archive, pas transférer son contenu via un éditeur texte. La page ne dépend pas d'un CDN. La taille de téléchargement initiale brute est d'environ 14 Mo ; les visites suivantes réutilisent le cache navigateur.

## Fonctionnement

Le moteur probabiliste exact est le dernier V9 autonome, exécuté en Python 3.12.7 WebAssembly dans un Worker séparé. L'interface et ses conseils sont repris à l'identique ; seules les requêtes locales `/api/` sont adaptées à des messages internes. Les données de calcul restent dans le navigateur, et le cache IndexedDB est propre à Maniements. Le service worker précache les ressources de son **seul sous-répertoire**. Le mode hors connexion fonctionne après la première visite et la mise en cache complète, sauf si l'utilisateur vide le stockage ou si son navigateur le purge. Le changement de teneur annule le Worker précédent, sans afficher de résultat périmé ; la réinitialisation peut demander quelques secondes. Aucun PDF ni fiche source dans ce dossier.

Les délais de cinq cartes difficiles ont été étendus pour les contraintes mixtes (budget exact), sans modification de score. A9/D106 termine en 89 s sur le navigateur de recette ; il reste trop lent pour une consultation immédiate. Les cas normaux sont beaucoup plus rapides. En cas de limite ou d'appareil à mémoire insuffisante, aucun résultat approximatif n'est présenté. Une alternative possible pour les calculs très lourds serait l'API du V9 Python natif sur un serveur existant avec file d'attente et cache, en conservant la même page ; elle n'est pas nécessaire pour l'usage courant et aucun hébergement payant n'a été activé.

Pour une mise à jour ultérieure, changer ensemble la version du moteur si ses résultats/caches changent, l'identifiant IndexedDB, le nom de cache du service worker, puis vérifier le rechargement. Le service worker ne supprime que ses propres caches (préfixe incluant son scope). Laisser la nouvelle version s'activer à la fermeture/rechargement de tous les anciens onglets.

## Licence et sources

Pyodide 0.27.7 : MPL-2.0, runtime officiel npm non modifié. Provenance et sommes SHA-256 dans `runtime/SOURCES.txt` et `runtime/SHA256SUMS`. Le code source correspondant est disponible au tag officiel https://github.com/pyodide/pyodide/tree/0.27.7 ; voir aussi https://pyodide.org/en/0.27.7/usage/downloading-and-deploying.html. Le runtime inclut CPython 3.12.7 et Emscripten 3.1.58 ; les notices correspondantes sont présentes. Le code de Maniements n'est pas une modification de Pyodide.

Candidate localement vérifiée, non publiée. Tests détaillés dans l'audit séparé. Ne rien fusionner/publier avant validation du propriétaire.

## Révision : cas triviaux et chicanes

La saisie et le guide acceptent désormais `-`, `–`, `—`, `−`, `‐` et `‑` lorsque le symbole représente à lui seul une chicane. Un symbole Unicode intercalé dans une teneur reste une erreur. Les cas analytiquement décidés ne déclenchent plus la recherche exponentielle : lorsque toutes les cartes visibles dépassent toutes les cartes adverses manquantes, le déclarant gagne exactement autant de plis que la longueur maximale des deux mains. Une carte visible unique autre que l'As ne gagne aucun pli contre la défense optimale. Les pourcentages, départs et guide restent exacts. Le guide vérifie les cartes observées, les cartes déjà jouées et les chicanes révélées, sans inventer de carte adverse.

La révision est testée localement et non publiée. Les IDs de cache/Worker ont été changés pour éviter tout mélange de versions. Le dossier et les chemins relatifs ne changent pas ; cette révision ne concerne aucun renommage d'URL.

## Révision : couverture exacte et parcours guidé

La relaxation du graphe doublé réutilise sa topologie pendant les itérations duales ; chaque réseau résiduel et ses capacités sont recalculés exactement. Les poids négatifs conservent leur traitement antérieur. Les preuves, les bornes et les probabilités restent inchangées. Le parcours guidé par preuve jointe ne reconstruit plus tous les historiques possibles : il ne vérifie que les décisions de la trajectoire effectivement observée, dans le même ordre de choix qu'auparavant. Les objectifs impossibles par longueur et les observations surnuméraires après la fin de la couleur sont refusés avant tout travail inutile.

Le cache de service worker change de version afin de servir les nouveaux fichiers. Les valeurs mathématiques, le schéma et les preuves déjà enregistrées restant compatibles, l'identifiant du cache IndexedDB et la version des clés numériques sont conservés : une mise à jour ne rend pas les calculs exacts déjà enregistrés inutilisables. Aucun changement de runtime ni de service externe.

## Expérience distincte : accélération des couvertures complexes de sept cartes

Les deux ordres de parcours et la borne disjointe exacte du repli par départ sont conservés. Les ensembles de contraintes actives sont représentés par deux masques compacts ; l'élimination des contraintes partageant un sommet évite de rescanner toute la liste à chaque noeud. La couverture historique conserve son ordre et précalcule les sommets autorisés et leur poids minimum. Les valeurs mathématiques, le schéma et les preuves restent compatibles avec le cache numérique existant. Candidat distinct, à vérifier dans le navigateur avant publication.

## Révision : conseils pédagogiques par objectif

La lecture des témoins vérifiés ajoute des formulations courtes (coup de sonde, fourchette, prise à l'économie) et des conditions observables, regroupées seulement lorsque tous les historiques concernés donnent la même décision. Les règles suivent l'ordre affiché ; la suite exacte reste accessible. Les scores, preuves, départs et décisions du moteur sont inchangés. Les anciens résultats exacts sont conservés ; les objectifs précédemment calculés en mode partiel peuvent enrichir leur texte à partir du masque de preuve enregistré, sans réoptimiser les probabilités. Si la projection n'est pas courte ou ne peut pas être vérifiée, le texte antérieur est conservé.

Les suites sont regroupées par carte de départ avant de détailler les prises différentes. Pour l'objectif de toutes les levées, seules les observations encore couvertes par la preuve déterminent le résumé ; le guide conserve tous les cas. Une suite de troisième tour plus naturelle n'est ajoutée après deux coups de sonde que si, pour chaque historique et chaque répartition certifiée, toutes les réponses légales adverses préservent la preuve d'atteindre l'objectif. Le guide peut proposer une suite équivalente. Les résultats numériques et les choix du guide historique ne sont pas modifiés.

### Rectification de rédaction

Les rangs A, R, D, V restent majuscules dans les sous-conditions. Si le premier adversaire ne fournit pas et que le témoin demande de fournir un honneur inférieur, le texte cite la carte exacte plutôt que « petit ». Les règles de décision, probabilités et sorties du guide sont inchangées. Les preuves numériques enregistrées sont conservées.

### Comparaison des petites cartes

Le résultat principal concerne toujours une réalisation explicitée. Le comparateur, placé avant les conseils, indique pour chaque objectif l'intervalle exact si toutes les réalisations ont été prouvées, sinon les seules valeurs observées (pas de borne garantie). Les seuils universellement garantis ou impossibles sont masqués ; les extrêmes différents sont accompagnés des mains concrètes correspondantes, ouvrables pour obtenir le maniement exact. La reprise précharge tous les résultats déjà enregistrés et examine d'abord les réalisations encore non calculées. Un résultat inconnu ne remplace jamais une probabilité prouvée. Le calcul optimal et le cache numérique sont inchangés.

### Conditions de réussite certifiées

Lorsque l'objectif est exactement décrit par une conjonction simple de répartition de la couleur et de position des honneurs manquants, le conseil l'explicite en langage de bridge. Le texte n'est ajouté que si le masque de cette conjonction est exactement égal au masque de la preuve optimale ; aucune supposition sur les cartes cachées ne change le maniement. Si les cas de réussite sont trop complexes, aucun résumé incertain n'est ajouté. Un ancien objectif partiel peut enrichir son texte à partir du masque déjà enregistré, sans réoptimiser, seulement si le conseil reconstruit est le même. Les calculs et les décisions du guide sont inchangés.

### Ergonomie PC

Deux champs empilés sans libellé visible (les libellés accessibles sont conservés), légende compacte, et toutes les probabilités non triviales regroupées avant le détail sélectionné. Les seuils non aboutis restent explicitement signalés, sans conseil inventé ; le choix actif est conservé après une récupération de résultats. L'affichage mobile garde la présentation antérieure. Les calculs, les textes des conseils, les données enregistrées et les actions du parcours guidé restent inchangés.

### Finition visuelle PC

Palette bleu nuit et vert doux, saisie centrée, choix des probabilités plus lisibles, traitement graphique des conseils et des conditions certifiées. Le bandeau des petites cartes occupe moins de hauteur en affichage PC, sans changer ses actions. La présentation mobile et le moteur sont conservés.

### Parcours et comparateur simplifiés

Validation de saisie immédiate, erreurs localisées, cartes manquantes calculées à partir des informations publiques et incertitude des x explicitée ; la référence concrète des probabilités est immédiatement visible. Un comparateur automatique est tenté seulement pour au plus six réalisations, avec un budget local de 1,8 s ; les résultats incomplets restent observés, le bouton de poursuite conserve le budget manuel historique. Les intervalles prouvés sont affichés près des probabilités, et le retour depuis un exemple restitue la comparaison initiale. Le guide affiche les cartes adverses effectivement légales dans l'historique public, sans information sur les cartes cachées ; les mêmes décisions sont utilisées, avec un bouton direct, undo et fermeture accessibles. Le changement de version n'invalide pas les preuves numériques du cache.

### Confort mobile et suivi des calculs

Les deux champs empilés, la légende et les sélecteurs d'objectifs sont maintenant adaptés aux écrans étroits ; un seul détail est déployé à la fois, sans modifier les seuils. Les tableaux avancés distinguent exactement les meilleurs départs de l'objectif sélectionné et les ex æquo via comparaison des fractions. Les calculs peuvent être interrompus et repris ; le premier chargement et le nombre d'objectifs prouvés sont des états observés (pas de pourcentage de temps estimé). L'arrêt conserve les preuves déjà affichées ou les résultats de comparaison précédents. Une icône originale locale est intégrée au manifeste, à l'onglet et à l'écran d'accueil. Aucune modification du moteur numérique ni de la version de son cache.

### Fond sans répétition

Le dégradé est unique et ancré en haut de page, sur toute la hauteur disponible, y compris lorsque les champs sont vides ; aucune rupture horizontale du fond.

### Dernière combinaison saisie

La légende est placée sous les deux champs. La dernière combinaison valide entrée par le joueur est mémorisée localement et affichée uniquement en texte indicatif grisé à la prochaine ouverture ; les champs restent vides et aucun calcul n'est déclenché. Les exemples ouverts depuis une comparaison ne remplacent pas la saisie mémorisée. Aucun historique, aucun compte, aucun transfert réseau.

### Comparaison et stabilité visuelle

Les comparaisons automatiques restent compactes, avec un résumé explicite si toutes les probabilités sont identiques. Une comparaison complète est affichée/masquée sans nouveau calcul ; les valeurs exactes restent visibles près des objectifs, et la moyenne incomplète peut toujours être poursuivie. La mention de l'exemple concret ne contredit plus une invariance prouvée. La gouttière de défilement reste stable et un résultat devenu obsolète est masqué sans effondrer la hauteur du document pendant la saisie et le calcul. Les résultats obsolètes ne sont pas interactifs ni exposés comme courants, et la hauteur réservée est libérée à la fin.

### Comparaison accélérée par classes de rangs

Une bijection de cartes qui conserve l'ordre de tous les rangs adverses et, dans chaque intervalle de rangs amis, les effectifs Nord et Sud conserve chaque comparaison carte amie/adverse. Les inversions éventuelles entre deux cartes amies ne changent que la main gagnante, jamais le camp gagnant ; le prochain départ peut toujours être choisi dans l'une ou l'autre main (rentrées illimitées). Les ensembles de politiques publiques réalisant chaque seuil ont donc les mêmes poids. La comparaison des petites cartes regroupe ces classes avant le calcul des seules probabilités demandées. Aucune identité de carte, aucun conseil ni parcours n'est réutilisé : les exemples continuent de calculer leur propre maniement. Les preuves existantes sont réutilisées ; tout désaccord entre valeurs certifiées force le mode de comparaison historique. La moyenne statistique est calculée séparément sur demande si nécessaire, et n'efface jamais un intervalle déjà prouvé. Les intervalles conditionnels de chaque petite carte ne sont présentés que si toutes les réalisations sont prouvées. Le moteur d'optimisation, ses poids et la version de son cache restent inchangés ; les classes ont une clé numérique distincte.

## V35 — précalcul numérique facultatif du comparateur

Le fichier `rank-proofs-v1.json` contient 9 873 courbes complètes, représentatives de classes de rang mathématiquement équivalentes. Chaque ligne est une suite d'entiers sur le dénominateur exact C(26,13)=10 400 600. Les preuves proviennent de l'audit indépendant des seuils, des courbes intégrales et de 2 849 classes supplémentaires vérifiées par deux solveurs. Aucune moyenne, décision de jeu, explication ni carte de départ ne vient de cette table. Le moteur calcule toujours les conseils pour la main effectivement saisie. Chargement facultatif lors de la première comparaison, vérification SHA-256, taille et délai bornés ; fichier absent ou invalide : calcul exact normal. Aucun appel serveur de calcul.

## V36 — accélération exacte des conseils et des calculs

Les masques d'attribution adverse sont construits par blocs binaires périodiques ; le poids d'un ensemble d'attributions est une somme entière des effectifs par classe de poids équiprobable. La recherche des conditions de deuxième pli élimine seulement les branches impossibles (plus d'actions distinctes que de règles disponibles) ou strictement plus longues qu'une solution déjà trouvée ; le classement des solutions et les ex æquo restent identiques. Aucun raccourci probabiliste ni changement de décision, de texte, de cache numérique ou de parcours.

Recette locale : 141 combinaisons de 3 à 12 cartes, résultats JSON complets identiques à V35 hors durée (probabilités, conseils, moyennes, distributions, départs, suites), 0 différence, y compris les cas coûteux. Temps cumulés indicatifs sous concurrence : 251 s contre 75 s, médiane 0,526 s contre 0,403 s. Sur deux exemples mesurés séparément sous charge, D8/976 : 8,28 s → 1,09 s ; 98/R76 : 5,70 s → 0,61 s. Les taux réels dépendent de l'appareil et de la combinaison. Vérification navigateur Chrome du guide D8/976, ARXx/xxx 7,11 % / 57,75 % et comparaison intégrale des 60 réalisations (56,46–57,75 %). Aucun test sur un iPhone physique.

## V37 — interface Ardoise

Disposition à deux colonnes sur ordinateur, saisie au-dessus des objectifs sur petits écrans. Titre typographique, notation sur deux lignes en italique, cartes manquantes connues en gras et inconnues sur une ligne séparée. Les mêmes objectifs, conseils, comparateur, parcours, détails avancés et sauvegarde locale de la dernière saisie sont conservés. Le code de calcul, les poids, les preuves, le worker, les fichiers WASM et le transport sont identiques à V36. Version du cache statique mise à jour et feuille de style locale mise en cache ; aucun cache d’une autre application n’est touché.

Recette Chrome : ordinateur, 320, 375 et 601 px ; combinaison ARXxx/xxx (13,57 %, 81,96 %, 98,04 %), ARXx/xxx (7,11 %, 57,75 %), comparaison complète 60/60 et retour à la combinaison, parcours guidé avec choix légal et annulation, détail statistique 2,595 levées pour ARX7/654, réouverture avec les valeurs mémorisées en placeholders et champs vides. Aucun débordement horizontal sur les trois largeurs. Les fichiers de calcul ont été comparés octet pour octet avec V36. Safari/iPhone physique non testé.

## V38 — saisie allégée

Titre de saisie explicite, suppression des deux textes redondants et centrage de la notation sur deux lignes. Aucune modification du JavaScript applicatif ni du moteur. Cache statique renouvelé. Vérifications ciblées du HTML, des CSS et des empreintes ; recette visuelle à refaire lorsque le navigateur de test est disponible.

## V39 — typographie et état vide

Titre de saisie plus petit et non gras, cartes manquantes centrées et deux-points après « parmi », état vide centré en italique gris identique aux placeholders. Aucun changement de calcul ; seule retouche textuelle dans updateMissing. Tests ciblés sur le rendu logique des cartes manquantes (singulier, pluriel, exact, aucune, invalide) et les styles responsive. Navigateur de test indisponible.

## V40 — actualisation fiable

Les pages et ressources applicatives sont demandées au réseau sans cache HTTP, avec repli sur la dernière copie locale en cas de panne. Le runtime Pyodide reste cache-first pour préserver la rapidité. Installation avec rechargement des ressources, activation automatique et prise en charge des onglets existants ; seuls les caches Maniements de ce même périmètre sont supprimés. Pas de rechargement forcé de l'interface ni de modification du moteur ou de la sauvegarde locale.

Recette : simulation des événements du service worker (installation/activation, deux versions successives et URL avec query, repli hors ligne et HTTP 503, runtime cache-first, autres applications et requêtes Range ignorées). Chrome : actualisation d'une copie V39 vers V40 puis trois F5 successifs, nouvelle interface conservée ; calcul ARXxx/xxx = 13,57 %, 81,96 %, 98,04 %. Pas de modification des fichiers de calcul.

## V41 — objectifs et explications

Le bloc central affiche directement les probabilités « au moins » sous un titre sémantique. Les informations de maximum restent visibles lorsqu'il n'y a pas d'objectif pertinent ou que le calcul reste incomplet ; la référence à la réalisation concrète des petites cartes est déplacée dans le comparateur. Les conditions de réussite certifiées se trouvent directement sous l'objectif et précèdent le bloc de jeu. Le premier tour et la suite sont regroupés dans le même fond vert, avec un espacement entre les tours et une liste en retrait pour les suites conditionnelles. Les conditions exactes de la combinaison AR10x / xxx pour quatre levées autorisent la formulation pédagogique concise approuvée ; les autres exceptions et conditions issues du moteur restent présentes. Le guide interactif et les suites détaillées, les résultats numériques, la comparaison et les fichiers de calcul restent inchangés.

Recette Chrome : ARXx/xxx 7,11 % / 57,75 %, sélection des deux objectifs, comparaison intégrale des 60 réalisations (56,46–57,75 %), sélection de l'exemple minimum, retour et parcours guidé. Largeurs 320 et 375 px (AR106/543 et 654/ARX7), texte correct, 7,11 %, aucun débordement horizontal. Aucun test physique Safari/iPhone.

## V42 — six levées avec R9 / A10xxxx

Formulation pédagogique concise « Conditions : D et V secs du même côté », « Tirer en tête. » pour l'objectif de six levées, seulement si le résultat exact et la combinaison concrète correspondent. Les quinze placements possibles des quatre petites cartes ont été comparés au solveur exact, adversaires jouant toute carte légale, et la stratégie déterministe Roi puis As puis cartes maîtresses garantit six levées dans les mêmes attributions qui donnent l'optimum de 6,7826087 %. Aucun changement des objectifs de cinq ou quatre levées, ni du parcours guidé, ni du moteur. Le parcours guidé peut proposer une stratégie équivalente.

## V43 — trois levées avec DVxx / Axx et chargement central

Les 90 placements des petites cartes ont été évalués deux fois : solveur exact par objectif, puis même solveur contraint aux deux premières rondes (As, petit vers DV, en laissant passer le Roi intercalé). Les 90 donnent exactement 7 173 830 / 10 400 600 = 68,9751553 %. Le masque optimal de réussite du maniement contraint est exactement l'union des cas Roi placé, Roi sec derrière et répartition 3/3 ; les conditions et le texte du deuxième tour sont simplifiés pour cette famille et cet objectif uniquement. Aucun changement de moteur, calcul, parcours détaillé ou probabilités.

La préparation et le calcul apparaissent dans le bloc central. Indicateur indéterminé lorsque la progression est inconnue ; barre déterminée seulement à partir des comptes réels d'objectifs ou classes de calcul prouvés. Annulation, reprise et erreurs conservées ; les erreurs de saisie restent près des champs. Réduction des animations selon la préférence système ; zone de résultats réservée pendant saisie/calcul pour éviter l'effondrement de la page. Chrome PC + 320/375 px : chargement indéterminé et progression prouvée 2/4, comparaison 3/9, annulation/reprise (délai de test piloté), retour à l'affichage complet, aucun débordement ; moteur réel DVxx/Axx 68,98 %, orientation inverse A54/DV76, parcours légal, retour et validation de saisie. Cache statique et empreintes vérifiés. iPhone physique non testé.

## V44 — conditions de réussite certifiées pour tous les objectifs

Les conditions sont désormais produites directement à partir du masque exact de réussite de la stratégie publique retenue, indépendamment de la présence d'un texte pédagogique préexistant. La fusion des placements, répartitions et honneurs secs autorise les conjonctions et disjonctions. La recherche de clauses a un nombre d'opérations borné ; une formule n'est rendue que si son union est rigoureusement le masque de réussite. En l'absence de formule courte, la vue repliable regroupe exhaustivement les configurations gagnantes, avec une représentation compacte des petites cartes indifférentes uniquement lorsque toutes les réalisations correspondantes sont prouvées. Le référentiel Est/Ouest est tourné correctement lors de l'inversion des mains. Aucune condition ne vient d'une simple probabilité ou d'une approximation.

Les résultats déjà mémorisés restent utilisables. Lorsque leur ancien masque est conservé, les nouvelles conditions sont construites sans recalcul ; pour une ancienne courbe complète sans masque, une reconstruction bornée de la stratégie publique déterministe est tentée, sans modifier ni invalider les résultats prouvés si la reconstruction n'aboutit pas. Un ancien résultat sans masque non récupérable conserve sa probabilité et l'ancienne condition sûre lorsqu'elle existe ; aucune condition n'est inventée. Le moteur numérique, les poids, les décisions de jeu, les variantes, le guide et les preuves précalculées restent inchangés.

RV9x/xxxx : la double impasse économique pendant les deux premières rondes et la continuation optimale ont été vérifiées sur les 30 placements possibles (24,56521739 % pour trois levées). Le masque est exactement l'union des cas D et 10 placés avec A placé ou partage 3/2, plus A-D secs placés. Le troisième tour n'est pas décrit comme une impasse mécanique : le parcours détaillé reste nécessaire selon les cartes observées.

Recette : 24 combinaisons réelles comparées à V43, résultats JSON complets égaux hors durée et nouveau champ explicatif ; 31 certificats réels et 45 masques supplémentaires décodés indépendamment, 76/76 identiques aux masques sources (43 formules, 33 configurations groupées). Temps natif de génération médian 7,6 ms, maximum 46 ms dans cet échantillon. Migration d'anciens caches complets et partiels dans les deux orientations ; navigateur Chrome PC + 320/375 px, sélection des objectifs, formule RV9x/xxxx à trois levées, vue détaillée à deux levées, rotation Est/Ouest, AD/87 50 %, aucun débordement horizontal. iPhone physique non testé.

## V45 — parcours pli par pli et saisie par ordre décroissant

Le bouton du même objectif ferme désormais le parcours même pendant un calcul ; un nouveau clic repart du début. Le changement d’objectif ou de combinaison ferme le parcours et les réponses tardives ne peuvent plus le rouvrir ni remplacer une autre session. Les boutons signalent leur état, le retour d’une carte et la fermeture restent disponibles suivant le calcul ; le remplacement de la liste d’objectifs lors d’une récupération conserve ou ferme correctement le guide. Les calculs indépendants ne sont pas annulés par la fermeture d’un guide.

Dans les deux champs de saisie, les rangs valides sont ordonnés automatiquement en décroissant, sans confondre X/10 et x. La saisie inachevée du 10, une carte invalide, les chicanes, le collage de deux mains et la composition clavier sont conservés sans dissimuler les erreurs. Aucun changement de moteur ni des conditions V44.

Recette Chrome desktop 1280 et mobile émulé 390 : reproductions et contrôles du clic de fermeture, observations, retour, réponses asynchrones inversées, permutation d’objectif, édition de main, exemple de comparaison et retour, récupération des objectifs, tri progressif, collage et composition. Le vrai moteur WASM conserve les probabilités et le parcours légal ; aucune erreur JavaScript. Les tests ne couvrent pas Safari physique.

## V46 — maniements de sécurité certifiés et impasses forçantes

Un maniement de sécurité n'est annoncé que si une même stratégie publique prouve simultanément la probabilité optimale de l'objectif courant et la garantie d'un nombre inférieur de levées, strictement au-delà des cartes maîtresses immédiatement encaissables. La frontière exacte permet de vérifier les vecteurs déjà calculés sans nouvelle optimisation. Sur un résultat par seuil, une tentative de faisabilité jointe bornée à 0,5 s vérifie un masque optimal déjà prouvé ; une absence de label ne signifie pas qu'une autre stratégie de sécurité serait impossible. Les résultats numériques, les conseils principaux et le parcours normal ne changent pas.

Chaque label de sécurité contient la preuve jointe exacte, le départ et, si nécessaire, les réponses contraintes ; le bouton dédié « Jouer le maniement de sécurité » utilise cette même preuve pendant tout le parcours. Les guides principal et de sécurité ne partagent pas le même état, même pour un objectif identique. R9/A107654 : objectif cinq levées 81,95652174 %, quatre garanties sur la ligne de sécurité, départ petit vers le 9 (Roi si D/V s'intercale ou en cas de chicane). R9/A105432 : trois garanties et non quatre, sans promesse erronée.

V9x/AR8x : 30 réalisations contrôlées exhaustivement, 26 atteignent l'optimum avec Valet puis 9 en impasse forçante. Les conditions simples « D placée + (10 placé ou 10 sec derrière) » et le taux exact 25,21118012 % correspondent à dix réalisations, celles où le 7 appartient à l'une des deux mains. La formulation n'est utilisée que pour ces dix exemples et l'objectif de quatre levées ; les autres conservent leurs conditions et stratégie propres.

Recette : 23 combinaisons réelles comparées à V45, résultats complets identiques en dehors de la durée et des nouveaux certificats de sécurité ; 18 certificats de sécurité vérifiés en reconstruisant la stratégie publique pour chacune des 720 attributions adverses et toutes les réponses légales (minimum garanti et masque optimal d'objectif exactement atteints). Guides habituels inchangés, migration d'ancien cache, vérification des réponses du premier tour et de la rotation. Chrome réel PC, 320/375px : deux guides indépendants et fermeture, R9/A107654 quatre garanties pour cinq optimales, R9/A105432 trois garanties, V97/AR86 25,21 % et préservation de l'exemple V92/AR83. Aucun débordement horizontal. Aucun test physique iPhone.

### Révision V47 : petites cartes décisives

Les 1 128 couples famille-objectif certifiés (973 familles), dédoublonnés y compris les chicanes, sont embarqués dans `spot-alerts.js`. L'encart de probabilité ne montre une alerte que si deux témoins compatibles démontrent à la fois un écart de probabilité et une différence de stratégie. Les cartes 2 à 7 déjà précisées filtrent les témoins ; une main entièrement précisée n'affiche pas l'alerte. L'écart constaté est exprimé en points, pas comme une variation relative ni comme une borne maximale garantie. Les probabilités, conseils, comparateur détaillé, moteur et caches numériques restent inchangés. Le cache de service worker change de version.

### Révision V48 : durée et navigation

Le temps écoulé est mesuré réellement pour le calcul principal, la recherche d'objectifs, la moyenne, la comparaison et le guide. Le temps restant est une estimation à partir d'unités de travail réellement terminées, actualisée en cas de ralentissement. Sans progression mesurable, l'interface l'indique au lieu de prédire une durée ; la comparaison affiche sa fenêtre de recherche approximative si disponible. Les flèches précédent/suivant restaurent les combinaisons valides successives du même onglet ; les frappes intermédiaires non finalisées remplacent l'entrée en cours et la restauration n'ajoute pas d'entrée. Le calcul et les caches numériques restent inchangés.

Les configurations gagnantes sont disposées en colonnes plus espacées, avec retour automatique à la ligne sur petit écran. La ligne des répartitions est masquée lorsqu'elle n'exclut aucune répartition ; sinon elle conserve la formulation « répartition …, selon les cartes adverses ». Le conseil du deuxième tour précise explicitement les cartes fournies au premier tour dans le cas signalé.

### Révision V49 : lisibilité des conseils et des premiers plis

Les règles adjacentes qui prescrivent le même profil complet d'action peuvent être regroupées, sous contrôle exhaustif des masques d'observation et de leur ordre. Le deuxième tour indique explicitement que ses conditions décrivent le premier pli. Cette clarification à l'affichage s'applique également aux conseils déjà en cache. Les probabilités, preuves, conditions et parcours guidés sont conservés ; la version numérique et l'identifiant IndexedDB ne changent pas.

### Révision V50 : parcours guidé au fil des cartes

Le guide de la frontière exacte ne matérialise plus l'arbre complet avant le premier pli. Il reconstruit uniquement le chemin public observé, en conservant le vecteur de preuve et les préférences de réponse des premières branches. Les méthodes numériques, les autres modes de guide et le cache des résultats restent inchangés. Le cas V9 / A876, qui dépassait le plafond de 100 000 nœuds du témoin complet, est rejoué intégralement dans le navigateur, avec retour arrière, fermeture et réouverture après rechargement.

### Révision V51 : diagramme du parcours guidé

Chaque pli est présenté en croix selon les quatre positions de bridge ; le petit chiffre indique l'ordre réel des cartes et la case active indique le défenseur attendu. Le pli courant reste auprès des choix, les plis précédents restent visibles en dessous. Les chicanes sont distinguées des cases non encore jouées. Mise en page responsive, aucune modification du moteur, des données sauvegardées ni des règles du guide.

### Révision V52 : table de jeu et audit des conseils

Les deux teneurs exactes du parcours restent visibles dans leurs positions initiales ; les cartes déjà jouées sont grisées. Les adversaires ne montrent que les cartes effectivement observées, avec indication de chicane lorsqu'elle est connue. La ligne « Encore dehors » recense les cartes non jouées qui ne sont pas dans les deux mains connues. Le pli actif conserve les positions et la numérotation ; les plis précédents et le retour arrière restent disponibles.

La projection pédagogique complète les conseils sans deuxième tour à partir des suites déjà certifiées (ou renvoie explicitement au parcours si aucune condition courte n'est prouvée). Les départs identiques au deuxième pli sont factorisés en conservant les branches du troisième ; les petites cartes ne sont généralisées que si elles forment un bloc contigu dans une seule main. La fourniture minimale sous un honneur maître est implicite lorsqu'elle est attestée sur toutes les réponses du témoin. Aucune modification du moteur, des données sauvegardées, des probabilités ou des décisions du guide.

### Révision V53 : parcours dépliable et interactif

Le parcours se déplie à l'intérieur du résultat de l'objectif choisi (ou du maniement de sécurité/de la moyenne), sans créer de seconde section. Les cartes encore dehors servent directement de choix de réponse : seules celles autorisées par le moteur sont activées, avec la chicane proposée au même endroit. Le défenseur attendu et le nombre de cartes dehors restent visibles. Le gagnant de chaque pli terminé est mis en évidence. Les cartes jouées, le clavier et le retour arrière restent disponibles ; aucun défilement automatique entre les choix. Les calculs, le moteur et le cache numérique sont inchangés.

### Révision V54 : temps restant et ouverture anticipée du guide

L'horloge ne montre plus le temps écoulé ; elle affiche une estimation du temps restant dès qu'une cadence réelle peut être mesurée. La recherche par objectifs émet un échantillon initial à zéro, et le mode de comparaison distingue sa fenêtre de recherche d'une prédiction de fin. Sans cadence mesurable, aucune durée fictive n'est affichée.

Lorsque l'objectif visible est calculé et le moteur libre, l'ouverture exacte du guide est préparée après 400 ms, avec un budget spéculatif de 1,5 s et sans action sur les cartes. Seul un résultat validé pour la même combinaison, le même objectif et la même génération est réutilisé. En cas d'échec, la demande explicite conserve le budget normal ; un changement de saisie invalide la préparation. Les algorithmes d'optimisation, les probabilités et le cache numérique restent inchangés.

### Révision V55 : combinaisons récentes

Les dix dernières combinaisons dont les objectifs utiles ont été prouvés sont accessibles via une liste compacte sous la saisie. Les réponses exactes déjà calculées sont conservées dans IndexedDB, dans une entrée distincte du cache interne du moteur (plafond de 8 millions de caractères). Une sélection, une nouvelle saisie équivalente ou la navigation précédent/suivant restitue le résultat sans appeler le moteur, même après fermeture et réouverture du navigateur. Les deux mains restent orientées et x/X distincts. Les résultats non aboutis ne remplacent pas un résultat terminé. Les calculs nouveaux, le comparateur et le parcours continuent à utiliser le moteur exact ; le préchauffage du guide attend aussi, si nécessaire, la fin de l'initialisation du moteur après une restitution instantanée. Le cache numérique et le moteur ne changent pas.

### Révision V56 : calcul et fourchettes

Le panneau central de recherche affiche uniquement « Calcul en cours » et la barre de progression, indéterminée jusqu'à réception d'objectifs réellement prouvés. Aucun état de préparation du moteur, estimation de durée ni bouton Annuler dans ce panneau. Un changement de saisie interrompt toujours la demande précédente. Les erreurs et reprises proposées à la fin d'une recherche restent visibles. Les estimations de durée sont également retirées des calculs secondaires, dont les commandes spécifiques restent disponibles.

Les conseils de départ vers une fourchette sont raccourcis lorsque chaque réponse possible du premier adversaire, y compris la chicane, est couverte par le témoin exact de la stratégie. Le test exige les cartes dans les bonnes mains, les cartes manquantes intermédiaires et l'absence de réponse d'exception. Les doubles fourchettes couvertes à l'économie suivent la même logique. Le texte des suites et les calculs, conditions et données de guide restent inchangés. Cette présentation s'applique également aux résultats déjà sauvegardés.

### Révision V57 : conditions de réussite plus naturelles

Les conditions exactes sont projetées sans modifier leurs masques. Deux positions symétriques prouvées deviennent « du même côté » ou « séparés » ; deux doubletons secs symétriques ne sont plus énumérés deux fois. Une longueur exacte et une carte dans cette main (ou dans la main de longueur complémentaire) se lisent par exemple « D seconde » ; les répartitions alternatives sont regroupées. Aucun autre cas n'est supprimé. La projection s'applique aussi aux réponses en cache. Moteur, probabilités, conseils de jeu, parcours et données numériques restent inchangés.

### Révision V58 : cache des combinaisons invisible

Le menu « Combinaisons récentes » est retiré. Le stockage des dix dernières combinaisons complètes, le plafond de taille, les clés de normalisation et la lecture instantanée à la ressaisie ou dans l'historique du navigateur sont inchangés. Les résultats conservés avant la mise à jour restent accessibles. Aucune modification du moteur ou de la logique du cache numérique.

### Révision V59 : suites pédagogiques et priorité à la sécurité

Les suites imbriquées certifiées sont présentées en vrais sous-cas indentés. Le départ commun n'est écrit qu'une fois ; une instruction de couverture littéralement identique dans tous les cas est regroupée. L'ordre des cas, les couvertures différentes et les exceptions restent intacts. Toute structure inconnue conserve le texte moteur, et les résultats antérieurs en cache bénéficient de la projection.

Pour chaque objectif, un maniement de sécurité certifié qui conserve la probabilité optimale est présenté en premier. La garantie se rapporte à son propre parcours exact. L'autre ligne conserve son texte et ses propres conditions de réussite ; elle n'est signalée « moins sûre » et repliée que lorsque la valeur exacte du meilleur départ correspondant montre l'impossibilité de garantir le seuil inférieur. En l'absence de cette preuve, les suites alternatives demeurent visibles, sans présumer une infériorité. La règle est générale, indépendante de la combinaison. Lorsque les petites cartes ne sont pas précisées, la garantie est explicitement rattachée à l'exemple de calcul : elle n'est pas affirmée pour toutes les réalisations. Le moteur, les données de calcul, les caches et la logique des parcours ne changent pas.

### Révision V60 : objectifs aux frontières 0/100 % et préparation du guide recommandé

Une mention compacte n'apparaît que si un objectif masqué (0 % ou 100 % dans l'exemple exact) change avec une réalisation compatible des petites cartes non précisées. Les 2 588 seuils documentés couvrent 2 150 passages à 100 % et 438 passages à 0 %. Le nouvel index statique utilise 78 281 valeurs prouvées regroupées par masques de cartes ; il vérifie les cartes spécifiées, l'inversion des mains et le nombre de réalisations compatibles. Seuls les intervalles dont toutes les réalisations sont connues sont affichés comme intervalles ; sinon des valeurs constatées sont indiquées. Aucune mention pour les mains exactes ou lorsqu'un objectif figure déjà parmi les probabilités. Ces indications sont distinctes des alertes de modification stratégique. La certitude d'un exemple générique non invariant n'est plus présentée comme celle de toutes ses réalisations. Aucun calcul, score ou preuve numérique n'est modifié.

Le préchauffage limité à 1,5 s s'applique au parcours de sécurité recommandé quand il est visible et, sinon, au parcours normal. Pas de calcul concurrent, aucun changement de cache numérique.

### Révision V61 : les conditions du maniement de sécurité lui appartiennent

La fiche de sécurité recommandée expose maintenant les conditions de réussite du nombre de levées visé, à partir de son certificat joint exact. Elle ne réutilise jamais le masque du maniement alternatif. Le masque de garantie, la carte de départ, le poids combinatoire du masque de réussite et la compatibilité des deux mains sont contrôlés, y compris après inversion. Les clauses sont construites comme une union exactement égale au masque certifié ; lorsque la recherche courte ne suffit pas, toutes les configurations gagnantes sont décrites par groupes exacts. La garantie inférieure demeure inconditionnelle pour la réalisation de calcul.

La projection se fait localement avec les données déjà présentes, sans sollicitations supplémentaires du moteur, y compris lors de la reprise du cache des combinaisons. Les conseils de continuation non établis restent dans le parcours guidé existant. Aucun changement de moteur, de score, de décision, de cache ou de guide.


## Révision V62 — objectifs de sécurité et parcours interactif

Le plancher naturel du jeu en tête est distingué du maximum garanti par une stratégie optimisée. Les objectifs supérieurs à ce plancher restent visibles même à 100 % ; le badge MS identifie ces objectifs garantis par un maniement. Les intitulés ne répètent plus « Au moins ». Les valeurs exactes restent inchangées ; les témoins manquants de sécurité sont enrichis si une preuve est disponible.

Le parcours pli par pli n'impose plus les coups du déclarant. Chaque carte jouable des deux mains est évaluée pour l'objectif et les observations actuelles ; blanc = optimal prouvé, rouge = moins bon prouvé, neutre = non conclu. Les cartes adverses inconnues restent possibles des deux côtés jusqu'à leur observation. Le retour arrière restaure les possibilités. Communications extérieures supposées disponibles, aucun renseignement caché.

Recette : R9/A107654, 6 = 6,78 %, 5 = 81,96 %, 4 = 100 % (MS), 3 naturellement acquises. Départs équivalents, choix non optimal, Dame d'Est, chicane, changement d'objectif et réouverture contrôlés sur Chromium avec le Worker WASM à 1280 et 320 px. Reprise d'un cache V61 après fermeture du navigateur sans nouvel appel au moteur (0,515 s pour le cas testé) ; les seuils génériques x et la plage 98,04–100 % restent cohérents. Les calculs nouveaux peuvent rester non conclus dans les positions coûteuses ; Safari physique non testé.

Le cahier des charges permanent et le fichier AGENTS.md centralisent désormais les règles produit et les contrôles à préserver pour toutes les modifications futures.


## Révision V63 — garanties conditionnelles

Une probabilité de 100 % dans un exemple générique n'est plus confondue avec une vraie garantie. Les plages certifiées qui franchissent 100 % deviennent la valeur principale, le badge MS n'apparaît qu'avec une preuve de garantie sur toutes les réalisations compatibles. Les conditions simples de possession sont dérivées des masques exacts ; aucune condition n'est extrapolée à des réalisations non résolues. Les 10 091 familles dont le seuil à 100 % est certifié sur chaque réalisation complétée sont indexées. Lorsque la couverture n'est pas exhaustive, les chiffres restent des valeurs constatées et la garantie est à confirmer.

Cas R9/AXxxxx : 6,78 %, 81,96 %, 98,04 à 100 % ; 7 et 6 requis. Possession partiellement précisée, inversion des mains, clavier, sélection, guide et rappel de l'ancien cache V62 vérifiés en navigateur réel à 1280 et 320 px. Les 2 588 seuils existants restent cohérents. Le moteur, les probabilités, les stratégies et le stockage numérique n'ont pas changé.


## Révision V64 — badge MS conditionnel

Le badge MS reste visible sur un objectif qui atteint 100 % sous condition de petites cartes ; la plage exacte et la description de la condition restent affichées. Le survol du badge indique le caractère conditionnel. Aucune modification du moteur, des données numériques ou du parcours.


## Révision V65 — rédaction de la garantie conditionnelle

Suppression de la ligne redondante « Le maniement ci-dessous correspond à l’exemple de calcul » dans le bloc de garantie conditionnelle. L’exemple demeure identifié dans le comparateur ; la condition, le risque et le badge MS sont inchangés. La projection pédagogique omet également le retour trivial vers l’honneur devenu sec après une impasse vers un doubleton, uniquement lorsque les observations et les suites exactes confirment ce cas. Le détail reste accessible.


## Révision V66 — fluidité et présentation du parcours

Le bouton conserve « Jouer pli par pli » avec chevron et état actif vert. Ouverture progressive et défilement doux, titre Objectif, suppression de la phrase sur les rentrées (hypothèse de calcul inchangée). Les cartes actives et passives utilisent des cases de dimensions identiques ; les emplacements des cartes impossibles sont invisibles mais réservés. La première carte choisie apparaît immédiatement en attendant le calcul exact. Sur ordinateur, le retour arrière est aligné sous Est à côté de la main basse ; la saisie clavier reste sur mobile. Suppression du qualificatif redondant « suite optimale » de l'autre départ.

Recette Chromium 1280 et 320 px : mêmes coordonnées et dimensions des mains et des cases avant/après premier clic, réponse adverse et retour arrière ; sur ordinateur, les cinq cartes adverses et la chicane tiennent sur une seule ligne dans le cas R9/AXxxxx. Tests d’ouverture/fermeture/réouverture, couleurs, clavier responsive et absence de débordement. Le moteur, les probabilités, les conditions et le cache restent identiques.


## Révision V67 — saisie, badge, panneau mémorisé et comparaison ciblée

Une case vide avec exemple grisé valide cet exemple au départ du focus si l’utilisateur n’a rien saisi. Une suppression volontaire, une frappe ou une composition ne déclenche pas la validation. Le calcul suit le chemin de saisie normal, avec le cache existant. Le cadre et les lettres MS ainsi que le numéro d’objectif associé sont rouge vif, le badge reste aligné sur la ligne. Recette Chromium 1280 et 320 px : exemples mémorisés, validation sélective, suppression volontaire, frappe et composition, objectifs exacts et couleur/alignement.

Le parcours s’ouvre désormais dans un panneau modal au fondu, avec fond assombri, sans défilement de la page. Fermer par clic extérieur, Échap ou bouton ; réouvrir la même combinaison et le même objectif restaure instantanément les observations confirmées ou reprend le calcul interrompu. Cases stables, retour arrière et couleurs exactes conservés. Les alternatives strictement inférieures ne sont plus affichées dans le conseil principal. La condition de petites cartes ne précise pas le côté lorsqu’il est évident.

La comparaison sur ordinateur démarre en arrière-plan dans un Worker isolé après le résultat principal. Aucun affichage intempestif, aucun remplacement des données de calcul principales ; réutilisation des résultats prêts, annulation à la saisie et priorité au parcours. La comparaison visible filtre l’objectif sélectionné, y compris les détails par petite carte. Le calcul à la demande reste disponible sur mobile. Recettes Chromium 1280 et 320 : panneau/fermeture extérieure/Échap, mémorisation par objectif, absence de saut, sélection des cartes, comparaison filtrée ; Worker réel en arrière-plan, annulation, absence de doublon et reprise. Les 448 156 cas de conditions recontrôlés, notamment les formulations sans indication de main. Moteur mathématique inchangé.


## Révision V68 — affinage des objectifs, historique et aperçu automatique

Le badge MS seul reste rouge ; le nombre de levées reprend la couleur habituelle. Le badge est centré sur l’intitulé et les titres sont alignés même lorsque les pourcentages occupent plusieurs lignes. Suppression du doublon « Voir les suites ». Le parcours modal conserve les dimensions des cartes : les cartes adverses impossibles restent grisées et non interactives. L’historique chronologique tient sur une ligne par pli, y compris le pli en cours, et le gagnant est mis en évidence. Le bouton Effacer remet à zéro le parcours de cet objectif sans modifier les mains. Les légendes redondantes sont retirées.

Le résultat de la comparaison des petites cartes s’affiche automatiquement et en lecture seule pour l’objectif sélectionné, sans bouton de comparaison ni action modifiant les mains. Les intervalles conditionnels proviennent des résultats exacts ; à défaut, les valeurs partielles et exemples observés sont identifiés comme tels. La tâche de fond reste indépendante, interrompue en cas de saisie ou de parcours et réutilisée par objectif. Le moteur, les données de calcul et les caches restent inchangés.


## Révision V69 — accélération certifiée de la comparaison

Audit PC de 30 saisies / 54 objectifs. Réutilisation de 81 130 courbes exactes issues des campagnes précédentes dans une archive compressée vérifiée à la demande. Les réalisations sont énumérées et évaluées uniquement à partir de courbes prouvées ou d’extrêmes rigoureusement égaux ; le Worker Python conserve le contrôle des cas restants et des erreurs de chargement. Suppression des faux écarts flottants. 27 241 / 27 339 familles entièrement couvertes, 98 restent sur le Worker ; 11 044 / 11 058 saisies partiellement précisées contrôlées couvertes. Médiane sur dix comparaisons 6,834 s → 0,168 s (dont V9x/Rx >20 s → 0,165 s). Les probabilités principales, le moteur, les conseils et le cache numérique sont inchangés. Rapport et limites : [AUDIT_V69.md](AUDIT_V69.md).

## Révision V70 — calcul principal plus léger et conseils plus courts

Élagage exact des frontières, regroupement des rangs actifs et départage des témoins par numérateurs entiers (même dénominateur), sans modifier les règles du moteur, les probabilités, les stratégies ni les formats de cache. 21 comparaisons Chromium/WASM à charge utile identique hors durée ; médiane hors cache 1,745 → 1,466 s. Les 11 textes les plus longs sont raccourcis grâce aux équivalences des conditions et des actions vérifiées sur les observations du premier pli. En l'absence de preuve, conserver la formulation intégrale et le parcours. 54 objectifs contrôlés, aucun changement de probabilité ou de badge. Voir [AUDIT_V70.md](AUDIT_V70.md) pour les mesures, preuves et limites.

## Révision V71 — 35 familles supplémentaires accélérées

L'archive de preuves de comparaison contient 81 224 courbes exactes (+94) : 29 calculs directs et 65 déductions à bornes égales. 27 276/27 339 familles (99,77 %) sont maintenant résolues sans Worker ; 63 restent sur le chemin exact de repli. Aucun changement de résultat dans les 27 241 familles déjà couvertes. L'archive chargée à la demande n'augmente que de 436 octets. Rapport, méthode et preuves reproductibles : [AUDIT_V71.md](AUDIT_V71.md). Moteur, pédagogie et cache numérique inchangés.

## Révision V72 — conditions utiles des objectifs masqués

Lorsqu'un objectif n'a pas de fiche parce qu'il est naturellement acquis ou impossible dans l'exemple générique, sa notice compacte indique directement la condition de petites cartes si la preuve exhaustive permet de la formuler. Sinon, conserver la plage prouvée ou les valeurs constatées. Une alerte de changement de maniement associée ne répète plus l'objectif et distingue son écart entre deux réalisations du domaine complet des probabilités. Aucun calcul, cache ou badge MS modifié.

Recette PC Chromium, 10 combinaisons comparées V71/V72 (dont X98xx / -, mains inversées, X987x / -, X984x / -, X9876 / -, R9 / AXxxxx et inverse) : objectifs, probabilités, mains, badges et détail de sécurité identiques. X98xx / - : 100 % avec le 6 et le 7 ; sinon 39,76 à 55,03 %. L'écart stratégique de 15,27 points correspond à deux réalisations certifiées, pas à l'étendue globale. X987x / - : 100 % avec le 6 ; sinon 41,19 à 55,03 %. Contrôle des conditions sur 448 156 cas, dont 318 168 conditions exactes, 180 couvertures partielles sans fausse garantie.

Recette complémentaire : 28 656 rendus de seuils masqués simulés (15 358 conditions formulées, 52 couvertures partielles, 1 216 alertes stratégiques sans répétition). Migration Service Worker V71 → V72 en Chromium réel : ancien résultat rappelé en 0,543 s sans appel au moteur ; archive vérifiée, cache préservé.

## Révision V73 — finition pédagogique

Les garanties conditionnelles admettent désormais une alternative de deux conditions courtes, chacune contrôlée contre toutes les réalisations compatibles. 449 couples famille/objectif génériques supplémentaires reçoivent une condition exacte ; la conjonction simple existante et le badge MS restent inchangés. Conseils plus naturels grâce à la reconstitution de tous les premiers plis possibles, la teneur restante et l'élimination des gestes de fourchette redondants lorsque le témoin le prouve. R9/A107543 : retour au Roi sec non répété ; ARX97/654 : réponse effective plutôt qu'une énumération d'honneurs jamais joués. [AUDIT_V73.md](AUDIT_V73.md) : contrôles mathématiques, pédagogiques, UI et migration du cache. Moteur et données inchangés.

## Révision V74 — suite de la recette joueur

Les manœuvres naturelles prouvées sont résumées (« Tirer en tête ») et les
renvois génériques au parcours exploitent désormais les observations
publiques certifiées pour décrire le deuxième départ. Les listes complexes
restent repliées. Survol des cartes rouges : perte exacte en points de
probabilité lorsqu'elle est certifiée. Comparateur : ne plus répéter
« aucune différence » lorsque toutes les réalisations donnent déjà le
pourcentage affiché, tout en gardant l'exemple concret et les plages
utiles. [AUDIT_V74.md](AUDIT_V74.md) détaille les preuves, la recette et les
limites. Moteur mathématique, archive et compatibilité des caches inchangés.

## Révision V75 — couverture des anciennes projections et conditions groupées

Correction du défaut reproduit par RV9x/xx : la voie partielle et les
anciennes formulations complètes disposent maintenant d'une projection
certifiée des réponses et départs, sans exiger une nouvelle donnée
numérique ni invalidation du cache. Les conditions groupées sont
résumées par un succès exact, son complément de l'échec, ou une
information nécessaire/suffisante clairement désignée. Les détails
restent disponibles. [AUDIT_V75.md](AUDIT_V75.md) donne les preuves
et les limites de la recette 71 combinaisons / 123 objectifs, dont
72 anciennes lignes et 42 occurrences de certificats groupés.
Aucun moteur ni archive de calcul modifié.

## Révision V76 — recette nocturne et conditions lisibles

961 entrées distinctes calculées et rejouées en navigateur, 1 375
objectifs affichés (228 MS). Les conditions exactes à plusieurs branches
s'affichent sur des lignes distinctes lorsqu'elles tiennent raisonnablement ;
les dix anciens compteurs de cas seuls sont remplacés par leurs conditions
complètes dans les corpus testés. Accords « D sèche », « D placée » corrigés.
Preuves indépendantes de la rédaction, des certificats groupés et du
plancher naturel, scripts reproductibles conservés. [AUDIT_V76.md](AUDIT_V76.md)
détaille les résultats et les sept cas où un ancien payload partiel ne
détermine pas une carte de départ précise. Calculs, archive et caches inchangés.

## Révision V77 — transmission du départ exact des témoins

La métadonnée de départ déjà calculée par le témoin est transmise dans
`witness_first_action`, distincte du champ utilisé par le départage
mathématique de sécurité. Les anciens résultats récents peuvent récupérer
cette seule métadonnée depuis une preuve existante dans un Worker
borné et indépendant, uniquement si les tableaux et conditions
correspondent. Pas de nouveau calcul de combinaison ni de changement
de stratégie, de probabilité ou de format de cache ; aucune fausse
précision si la preuve manque. [AUDIT_V77.md](AUDIT_V77.md) contient
les vérifications, incl. 924 expressions de conditions et 659 certificats
de sécurité contrôlés indépendamment.

## Révision V78 — distinguer la sécurité et comparer les départs

Le parcours du maniement recommandé distingue les pertes de la garantie inférieure et les pertes de probabilité de l’objectif supérieur, preuves exactes à l'appui. Le guide ordinaire reste indépendant. Les détails avancés sont accessibles aussi après une réponse partielle : calcul exact et progressif à la demande, valeurs non prouvées explicites, priorité au parcours et cache de résultats séparé. 88 départs dangereux vérifiés dans les deux orientations, 136 cellules comparées sans divergence. [AUDIT_V78.md](AUDIT_V78.md).

## Révision V79 — probabilité pendant le parcours et comparaison de maniements

Probabilité exacte actualisée sans afficher de valeur périmée ; l'objectif seul et la garantie de sécurité restent distingués. Comparaison facultative de deux départs et de leurs suites optimales certifiées : répartitions gagnantes communes ou exclusives, échecs communs, poids et configurations détaillées. Calcul exact borné, sans nouvelle archive ni surcoût. [AUDIT_V79.md](AUDIT_V79.md).

## Révision V80 — places vacantes et meilleure formulation des suites

Mode exact facultatif paramétré par les cartes extérieures déjà connues chez les adversaires, avec départs et parcours conditionnels distincts. Simplification exacte des échecs singuliers et des départs du deuxième tour, et vérification de 240 réalisations d'une famille de maniements vers D puis A-intermédiaire, en excluant explicitement le cas A10xx où cette ligne est sous-optimale. [AUDIT_V80.md](AUDIT_V80.md).

## Révision V81 — explication de la sécurité conjointe

Projection des deux premiers tours depuis le certificat propre au maniement recommandé, avec règles concises ou détail des réponses ; traitement de toutes les observations possibles, même quand l’objectif supérieur ne peut plus être atteint. Préparation facultative et bornée en arrière-plan, cache additif. [AUDIT_V81.md](AUDIT_V81.md).

## Révision V82 — référence minimale et note tactique

Les x utilisent les plus petites cartes disponibles ; cache générique versionné, cache concret inchangé. Pour AR9x/10xx, note conditionnelle sur le 7 et la chute du 8, et une ligne plus simple certifiée pour les 20 réalisations à 578/805. [AUDIT_V82.md](AUDIT_V82.md).


## Bêta hybride isolée (29/12/2026)

Copie de test du prototype V82 : `/Maniements-beta/`. Stockage local, IndexedDB et service worker isolés de la version publique. Aucun changement de moteur ni de règles de jeu.


## Bêta hybride 2 (29/12/2026)

Réutilisation des masques Rust pour la rédaction exacte, sans refaire toute l’optimisation. Voir `AUDIT_HYBRIDE_V2.md`. La V82 normale est intacte.


## Bêta hybride 3 (29/12/2026)

Accélération de la rédaction exacte, recherche conjointe bornée de masques alternatifs, et probabilités de tous les départs disponibles immédiatement. Voir `AUDIT_HYBRIDE_V3.md`. Version normale intacte.

## Révision V83 — moteur hybride en production (29/12/2026)

Intégration de la bêta 3 validée ; mêmes conventions du moteur, stockage normal conservé, repli intégral sur le solveur historique si certificat incomplet. Voir AUDIT_V83.md.

## Révision V84 — ouverture instantanée du pli par pli

Pour un objectif ordinaire et sans observation, réutiliser toutes les probabilités exactes par départ déjà calculées, si elles constituent une table complète et cohérente. Aucun nouveau calcul initial ; le solveur historique intervient dès le choix d'une carte. Les parcours à deux seuils et aux places vacantes ainsi que la moyenne gardent leurs propres preuves. Voir AUDIT_V84.md.

## Révision V85 — maniements courts et honneurs secs

Préférence pédagogique pour un départ naturel et un honneur sec maître uniquement à obligation certifiée identique. Correction des clauses fondées sur la carte effectivement jouée ; première fourchette avec exception nécessaire si chicane. 980 objectifs V84/V85 identiques numériquement, et témoins modifiés contrôlés par l'ancien solveur de faisabilité. Stockage et caches numériques compatibles ; le cache historique conserve ses propres preuves. Voir `AUDIT_V85_CANDIDAT.md` (historique de recherche puis recette finale).

## Révision V86 — départ précis quand une petite carte change les chances

Le conseil principal précise désormais la petite carte certifiée lorsqu'une autre petite carte de la même main est moins bonne selon la table exacte des départs, avec indication concise des chances perdues ou de l'impossibilité. Aucun changement mathématique, aucun recalcul imposé et aucun avertissement spécifique à une réalisation générique x. Voir `AUDIT_V86.md`.

## Révision V87 — retour arrière instantané du parcours

Mémoire bornée des états publics exacts déjà visités, limitée au parcours ouvert : le retour arrière et le rejeu ne déclenchent plus de calcul lorsqu'une réponse complète a déjà été obtenue. La sécurité, les places vacantes, la moyenne, les résultats partiels et les changements de combinaison restent séparés. Chromium : 45 → 1 requête Worker sur 48 retours/rejeux, sans changement du moteur. Voir `AUDIT_V87.md`.

## Révision V88 — conditions de réussite regroupées

Les disjonctions d'honneurs ou de répartitions sont factorisées quand leurs autres critères sont rigoureusement identiques. Exemple : « A, D ou V chez le premier adversaire » plutôt que trois formulations séparées. La condition certifiée, le moteur et les choix du guide sont inchangés. 166 016 allocations contrôlées indépendamment, 11 recettes A/B réelles et migration hors-ligne vérifiée (cache numérique conservé). Voir `AUDIT_V88.md`.

## Révision V89 — petite carte singleton au départ

Lorsque le témoin public démontre que le joueur n'a plus qu'une petite carte dans sa main, écrire « jouer le 7 » plutôt que « jouer petit depuis 7 ». Conserver intégralement les formulations des x. 702 projections raccourcies sur 17 544, 40 tables de départ de deuxième tour mieux formulées ; même choix prouvé pour chaque réponse. Recettes A/B, parcours et migration hors-ligne vérifiées. Voir `AUDIT_V89.md`.

## Révision V90 — honneurs et longueur d'une même main

Regroupement des conditions exactes de position et de longueur, y compris les paires de clauses miroirs. Exemple : « A et R dans une même main de 3 cartes » au lieu de deux descriptions identiques chez chacun des défenseurs. 1 265 152 allocations vérifiées, 10 recettes A/B, aucune modification du moteur. Voir [AUDIT_V90.md](AUDIT_V90.md).

## Révision V91 — copies de cache inutiles supprimées

Les Workers facultatifs de sécurité et de comparaison des petites cartes ne renvoient plus les snapshots numériques jetés auparavant. La rédaction de sécurité seule ne reçoit plus le snapshot principal. Les neuf tâches de recette rendent exactement les mêmes résultats, avec 6,94 Mo de copies locales de snapshot évitées ; aucune modification du moteur ni du code des probabilités. Préemption, reprise et migration hors-ligne vérifiées. Voir [AUDIT_V91.md](AUDIT_V91.md).

## Révision V92 — comparaisons certifiées de petites cartes

L'archive locale V3 ajoute 173 courbes entièrement certifiées indépendamment : 34 des 63 familles génériques encore sur le repli sont désormais résolues sans Worker. 27 310/27 339 familles, 157 nouvelles saisies partielles dans l'échantillon ciblé. Deux saisies réelles auparavant partielles après 60 s sont devenues exhaustives en moins de 0,4 s après le résultat principal sur le navigateur de recette. Moteur, règles, saisie, guide et cache numérique inchangés. Voir [AUDIT_V92.md](AUDIT_V92.md).

## Révision V93 — garanties de sécurité cohérentes avec les petites cartes

Synchronisation de 63 familles de la table des seuils avec la preuve V3 : 236 réalisations et 48 garanties globales supplémentaires, sans changement du moteur, des courbes ni des alertes stratégiques. A/D1085x : 2 levées de 86,88 à 100 %, MS conditionnel avec le 7. Plus de 513 000 seuils contrôlés dans les deux orientations, aucune incohérence sur les entrées exhaustivement certifiées. Recette réelle et migration hors-ligne : [AUDIT_V93.md](AUDIT_V93.md).

## Révision V94 — alertes stratégiques sur saisies partiellement précisées

14 nouveaux couples de témoins certifiés indépendamment, qui identifient un vrai changement de départ optimal lorsque le premier couple n'est plus compatible. 234 346 saisies orientées contrôlées : 36 alertes supplémentaires, aucune ancienne altérée. V8 / A92x (2 levées) : 57,51 points entre deux réalisations ; probabilités et moteur inchangés. Voir AUDIT_V94.md.

## Révision V95 — ne pas confondre déblocage naturel et maniement de sécurité

R / Axx : le Roi et l’As sont deux levées naturelles, et non un objectif à 100 % nécessitant un maniement. Le second ordre fixe de jeu en tête préserve les maîtresses qui seraient écrasées, sans impasse ni observation de la défense. 14 449 paires concrètes non orientées améliorent leur plancher, 731 424 répartitions vérifiées indépendamment et 16 409 saisies génériques/partielles contrôlées. Les véritables objectifs, badges MS et probabilités restent inchangés. Voir AUDIT_V95.md.

## Révision V96 — fournitures forcées et observations adverses symétriques

La mention de la petite carte singleton obligatoirement fournie disparaît des conseils certifiés (objectifs et moyenne), sans modifier les décisions. Deux observations adverses identiques et symétriques sont formulées « l’un des adversaires ». D962 / 3, 1 levée : « présenter le 9 », puis les mêmes branches formulées plus brièvement. Voir AUDIT_V96.md.

## Révision V97 — réutiliser les explications certifiées

Les explications déjà construites à partir d'une preuve publique identique sont conservées dans un cache mémoire borné à 32 entrées. Lorsqu'une métadonnée enrichit un objectif, seuls ses détails sont reprojetés. Même HTML sur 514 résultats réels, même moteur, mêmes décisions, pas de nouveau cache persistant. Les retours à une combinaison complexe évitent de recalculer la rédaction ; voir AUDIT_V97.md.

## Révision V98 — accélération de la première rédaction

La recherche rédactionnelle du deuxième tour traite les intersections des observations publiques de 65 à 128 bits en quatre mots de 32 bits ; le chemin BigInt reste utilisé en deçà et au-delà. Les preuves, les choix et leur ordre, les budgets de recherche et les textes restent inchangés. 514 résultats réels identiques, 30,0 % de temps de projection cumulé évité et 39,4 % sur 60 comparaisons difficiles à froid. Voir AUDIT_V98.md.

## Révision V99 — jeu en tête : conditions sur les honneurs

La ligne de jeu en tête est aussi projetée lorsque le certificat porte sur la disposition des honneurs, si chaque allocation et chaque réponse légale attestent le même masque exact. AR107632 / 4, 7 levées : « Tirer en tête » au lieu de trois tours conditionnels superflus. 20 projections corrigées sur 514, règles numériques et parcours inchangés. Voir AUDIT_V99.md.

## Révision V100 — conditions groupées plus naturelles

17 résumés de conditions simplifiés sur 514 résultats réels, 1 766 → 1 059 caractères, avec égalité exacte des masques gagnants ou perdants. Le code numérique, les choix du guide, les archives et les caches persistants restent inchangés. Voir AUDIT_V100.md.

## Révision V101 — conditions exactes à plusieurs clauses

Synthèse des longueurs limites, des rangs ensemble et séparés et des rangs requis dans une main courte à partir des clauses exactes. L'égalité des masques est vérifiée indépendamment de la probabilité. 65 certificats reformulés sur 448 certificats à clauses examinés ; les courbes et politiques du solveur ne changent pas. Voir AUDIT_V101.md.

## Révision V102 — reprise fluide des parcours

Les états exacts déjà visités sont conservés avec le parcours lors de sa fermeture ; un même calcul encore en cours n'est pas lancé deux fois à la réouverture. 24 → 5 demandes au solveur sur 4 parcours, 20 retours et 4 réouvertures pendant calcul ; une réponse partielle doit toujours être recalculée. La sécurité, les places vacantes et la moyenne restent séparées, avec mémoire bornée. Aucun changement de moteur, de résultats ni de cache persistant. Voir AUDIT_V102.md.

## Révision V103 — passage instantané au défenseur

Quand un coup du déclarant possède une fraction exacte dans le parcours ordinaire, le défenseur suivant peut jouer immédiatement : sa main possible, ses cartes légales et sa chicane éventuelle dérivent de la même information publique, et la fraction est celle du coup effectivement choisi. Le calcul du prochain choix du déclarant après une observation adverse reste inchangé. Les modes conjoint, moyenne et places vacantes ne sont pas modifiés. 41 924 états et 287 861 répartitions contrôlés, 58 teneurs distinctes. Voir AUDIT_V103.md.

## Révision V104 — cartes adverses grisées immédiatement

La prévisualisation du pli par pli tient compte des places vacantes déjà
consommées et des chicanes, y compris au retour arrière. Elle ne réaffiche
plus les cartes devenues impossibles pendant le calcul. 143 304 états
vérifiés, dont 4 855 anciens affichages erronés corrigés ; aucun changement
de stratégie, du moteur ou des caches d'états exacts. Voir AUDIT_V104.md.

## Révision V105 — nommer la vraie fourchette

Les conseils modernes trop verbeux peuvent désormais être remplacés par
la fourchette exacte à deux cartes, même dans une main longue, lorsque
la table publique complète certifie la réponse et les exceptions.
81 objectifs raccourcis (−17,3 %), 531 réponses vérifiées, conditions,
probabilités et suites ultérieures inchangées. Voir AUDIT_V105.md.

## Révision V106 — reconnaître un objectif perdu après chicane

Une preuve bornée sur les cartes restantes après le premier pli
certifié permet d'identifier les cas où la chicane rend le seuil
hors d'atteinte, sans déduire cette impossibilité d'un simple
masque de réussite. Dix objectifs clarifiés ; 7 352 historiques
contrôlés. La garantie conditionnelle apparaît au niveau de
l'objectif, avant les maniements recommandés et alternatifs.
Aucune modification de moteur, de résultats ni de guide.
Voir AUDIT_V106.md.

## Révision V107 — éviter les répétitions du comparateur

Quand une garantie conditionnelle visible décrit exactement deux valeurs
(100 % si la condition est satisfaite, une seule autre probabilité sinon),
le comparateur ne répète plus les mêmes bornes par rang. La preuve complète,
le nombre de réalisations et les bornes du calcul doivent concorder. L’exemple
de calcul, les conseils, les notes tactiques et les comparaisons plus riches
ou incomplètes restent affichés. Voir AUDIT_V107.md.

## Révision V108 — exemples de départs selon les petites cartes

Lorsqu'une alerte existante est accompagnée de deux réalisations compatibles
et de mains de départ optimales opposées, afficher les cartes optimales et
leurs probabilités sous l'objectif. Chaque exemple est contrôlé avec tous
les départs du solveur natif, sans changement des conseils, des résultats ni
de l'alerte d'origine. Les autres alertes restent inchangées. Voir AUDIT_V108.md.

## Révision V109 — conseils après le premier pli

Une consigne pouvait demander une carte déjà fournie quand l'objectif était
atteint ou perdu. La projection reconnaît cet état terminal, et préserve
exactement les décisions sur les autres observations. Quand la contradiction
subsiste sur un objectif encore ouvert, la table certifiée de départs du
deuxième tour remplace la formulation erronée. 42 objectifs corrigés dans
514 résultats de référence, 1 928 observations examinées et 908 parcours
contrôlés indépendamment par le solveur natif. Aucun changement de moteur,
de probabilités, de conditions de réussite ou de cache de résultats.
Voir AUDIT_V109.md.

## Révision V110 — corriger immédiatement une carte

Revenir en arrière et Effacer restent utilisables pendant le calcul d’une
suite. L’état exact déjà mémorisé réapparaît sans attendre la réponse
précédente. La réponse tardive est isolée par l’identifiant de demande et
l’historique certifié, et ne peut pas contaminer le préchauffage initial.
Les nouveaux choix attendent toujours une évaluation exacte. Aucun
changement de moteur, de résultats ni de schéma de cache persistant.
Voir AUDIT_V110.md.


## Révision V111 — afficher le pli en cours

Après chaque quatrième carte, le diagramme reste visible pendant
l'évaluation. Dès que la suite exacte permet un nouveau départ, il affiche
le numéro du nouveau pli, sans cartes jouées ; le pli précédent avec son
gagnant reste dans l'historique compact. Le dernier pli terminé reste visible
à la fin de la couleur. Huit recettes A/B et la migration d'anciens caches
confirment l'identité des états, choix, probabilités et de l'historique.
Voir AUDIT_V111.md.


## Révision V112 — le Valet sixième à sept cartes

Pour quatre levées avec deux gros honneurs quatrièmes et un honneur-10
troisième en face (petites cartes 2–7), la condition et la suite du mauvais
partage 6–0 sont désormais lisibles. En cas de chicane derrière la
fourchette au premier pli, jouer vers celle-ci plutôt que citer de façon
opaque une petite carte déterminée. 360 réalisations orientées certifiées
par le solveur natif, politique indépendante sur 11 520 répartitions
et rotation. Aucun changement de probabilité ni de parcours.
Voir AUDIT_V112.md.

## Révision V113 — le troisième tour à huit cartes

La famille RDxx/A10xx, ARxx/D10xx, ADxx/R10xx (petites cartes
2–7) dispose désormais d'une explication complète : tirer les deux
honneurs puis, si V est encore dehors, jouer vers la fourchette
honneur-10. Condition de réussite par siège explicitée. Preuves :
540 orientations natives, 8 640 répartitions indépendantes et rotation.
Moteur et guide inchangés. Voir AUDIT_V113.md.

## Révision V114 — expliciter le coup de sonde avec D-V

Pour DVxx/Axx, trois levées : l'As puis petit vers D-V ne
suffisaient pas à expliquer la suite. Préciser le laisser-passer
du Roi intercalé et le renouvellement de l'impasse au troisième
tour. 180 orientations natives, 5 760 répartitions indépendantes
et leur rotation certifient la politique et le masque de réussite.
Aucune modification de probabilité ni de parcours ; couplage
strict à la famille 2–7. Voir AUDIT_V114.md.

## Révision V115 — observations clavier canoniques

Sur mobile, X/10, K/R et les signes de chicane doivent désigner le même
historique public. La conversion précède désormais le pré-affichage et le
mémo exact ; le rejeu ne recalcule plus inutilement ces états. Une saisie
impossible est refusée localement sans perturber le pli. Les cartes
cliquées, valeurs exactes et moteur restent inchangés. Voir AUDIT_V115.md.

## Révision V116 — objectif perdu dès la preuve exacte

Si la meilleure probabilité conditionnelle est certifiée à zéro après une
carte du déclarant, signaler immédiatement l'objectif hors d'atteinte, même
avant la prochaine observation adverse. Ne jamais confondre cette preuve
avec un calcul incomplet ou la perte de la garantie inférieure. Aucun
changement d'objectif, de données mathématiques ou de parcours.
Voir AUDIT_V116.md.

## Révision V117 — parcours avec une main chicane

La teneur concrète vide renvoyée par le moteur est désormais équivalente à
la notation de chicane `-` pour le début de guide, la projection exacte
après une carte et le pré-affichage public. Le diagramme reste visible et
les transitions déjà certifiées ne déclenchent plus de requêtes inutiles.
Les valeurs, preuves, moteur et caches existants restent inchangés.
Voir AUDIT_V117.md.

## Révision V118 — parcours de la moyenne maximale

Les départs de la meilleure ligne statistique réutilisent désormais la
colonne de moyennes exactes du résultat complet, lorsqu'elle satisfait le
certificat complet. Les transitions du déclarant vers le défenseur
réutilisent les observations légales déterminées par l'historique,
sans afficher de fraction de probabilité pour la moyenne.
Le moteur, les autres objectifs et les caches ne changent pas.
Voir AUDIT_V118.md.

## Révision V119 — différer les départs automatiques pendant le guide

Si la moyenne avancée finit pendant un parcours pli par pli, sa
comparaison automatique des départs attend la fermeture du guide.
Le calcul de la moyenne n'est pas interrompu ; le Worker principal
ne redémarre pas inutilement. Une nouvelle saisie, un panneau remplacé
ou une autre analyse explicitement lancée rendent le suivi obsolète.
Voir AUDIT_V119.md.

## Révision V120 — dix dans la main longue à sept cartes

Pour AD10x/Rxx, AR10x/Dxx et RD10x/Axx, objectif quatre levées
et petites du 2 au 9 (garde fraction exacte), expliciter l'honneur court, puis le plus gros
honneur long, et l'impasse au troisième tour si le défenseur derrière
la longue a défaussé et V reste dehors. Condition propre à la ligne :
V au plus troisième, ou V cinquième/sixième devant la fourchette.
Probabilité exacte 1961/3220 inchangée. Voir AUDIT_V120.md.

## Révision V121 — ouvrir le guide de moyenne depuis les détails partiels

Une fois la meilleure moyenne et les valeurs exactes de tous les départs
calculées séparément dans les détails avancés, le guide peut présenter
immédiatement le premier choix, même lorsque le résultat principal reste
partiel. Le maximum de la colonne des fractions exactes doit coïncider
avec la moyenne indépendante et les données garder leur contexte de la
même génération. Le certificat est conservé uniquement en mémoire ;
les calculs non achevés, les places vacantes et la sécurité conjointe
conservent le chemin antérieur. Aucun moteur ni cache modifié.
Voir AUDIT_V121.md.

## Révision V122 — détails avancés après reprise des objectifs

À la reprise d'un résultat partiel, les commandes avancées deviennent
accessibles dès qu'un objectif utile est prouvé. Les colonnes des
départs déjà calculés suivent les nouveaux seuils prouvés ; aucune
nouvelle demande si leurs valeurs sont déjà exactes. Les formulaires
existants, l'objectif sélectionné et le parcours restent préservés
lorsqu'ils sont toujours valides. Une colonne inconnue garde ses
tirets et peut être poursuivie. Aucun moteur ni cache numérique modifié.
Voir AUDIT_V122.md.

## Révision V123 — preuve préexistante utilisée par le repli petites cartes

Les 21 familles résiduelles qui disposent de courbes déjà certifiées dans
l'archive V3 mais absentes du repli natif peuvent désormais profiter de
236 signatures exactes supplémentaires. Le fichier léger est vérifié,
chargé seulement à la demande et mis en cache dans le scope Maniements.
Le solveur, le raccourci V3, les résultats, le guide et le cache numérique
restent inchangés ; les comparaisons incomplètes restent signalées.
Sur R9xxx/V, le contrôle réel est passé de 60,6 à 8,1 s avec 19/20 au lieu
de 8/20 réalisations prouvées pour deux levées. Voir AUDIT_V123.md.

## Révision V124 — effets des petites cartes par objectif certifié

La possession d'une petite carte peut être expliquée dès que toutes les
réalisations de l'objectif sélectionné sont prouvées. Un autre objectif
encore partiel ne supprime plus ces bornes exactes. Les seuils non terminés
conservent leurs seuls exemples observés, signalés comme partiels. Aucun
changement d'optimisation, de probabilité, de cache numérique ou de guide.
Voir AUDIT_V124.md.

## Révision V125 — dix avec deux gros honneurs, partage 4–4

Pour AD10x/Rxxx, AR10x/Dxxx, RD10x/Axxx, avec petites du 2 au 7,
objectif 4 : expliciter d'abord l'honneur isolé, puis le plus gros
honneur de la main avec le 10 ; si le défenseur derrière défausse avant
le troisième tour et V reste dehors, finesse vers la fourchette honneur-10.
Le Valet est placé ou au plus troisième derrière. Optimum 399/460
inchangé, contre 169/230 pour le jeu systématique en tête. Les cas 8/9
restent exclus de cette projection. Voir AUDIT_V125.md.
