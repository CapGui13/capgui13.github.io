# V76 — recette nocturne élargie et présentation des conditions

## Finalité

Vérifier sur un échantillon beaucoup plus large que le défaut remonté
sur RV9x/xx est traité dans les deux voies du calcul, sans annoncer un
audit exhaustif de toutes les teneurs possibles. La correction V75
est publiée et son code en ligne a été vérifié octet pour octet.
Cette recette complémentaire est centrée sur la rédaction, les
probabilités existantes, la sécurité, les conditions et le parcours
de jeu. Aucune modification du moteur.

## Nouvelle campagne de calcul

Deux échantillons indépendants et déterministes, reproduisibles
avec `audit_render_corpus.py --campaign 1` et `--campaign 2` :
324 + 637 entrées distinctes, stratifiées par nombre de cartes
connues, nombre d'honneurs et inversion des mains. Le premier couvre
5 à 10 cartes connues ; le second densifie les teneurs à 6–8 cartes,
où la voie partielle est plus fréquente. Chaque entrée est calculée
par le moteur d'origine et son payload exact est conservé pendant
la recette. Ces 961 entrées sont un échantillon, non une énumération
exhaustive des familles.

Les scripts de contrôle indépendants sont conservés dans le dépôt
pour rejouer les résultats :
- `node audit_advice_projection.cjs corpus.jsonl` décode les
  indications du premier pli et les départs du second, puis vérifie
  les réponses légales et les preuves incomplètes ou contradictoires.
- `node audit_condition_text.cjs corpus.jsonl` interprète la
  formulation française des conditions groupées et la compare,
  allocation par allocation, au certificat original.

## Amélioration issue du premier échantillon

Sur 324 combinaisons / 371 objectifs affichés, aucune des formulations
héritées « partir d’un petit de », « la suite dépend du premier pli »
ou « si les deux adversaires ont fourni petit au premier tour »
constatées dans l'ancienne voie n'est encore affichée sous cette
forme dans le relevé V75. Deux objectifs présentaient toutefois un
simple compteur de configurations (« 4 cas de réussite »), alors
que les quatre alternatives exactes tenaient à l'écran.

La V76 affiche les conditions multibranches raisonnablement courtes
sur des lignes séparées. Elle garde le détail déroulant lorsque
l'expression est réellement longue, en montrant le cas suffisant
compact uniquement si certifié, avec un label explicite. La logique
des conditions reste identique : seuls la disposition et les accords
grammaticaux (« D sèche », « D placée ») changent.

- Sur les 371 objectifs, les deux expressions auparavant masquées
  sont maintenant affichées entièrement, aucun compteur seul. Les
  24 occurrences de « D sec » et 17 de « D placé » sont corrigées.
- 251 formules préexistantes identiques après normalisation des accords ;
  60 occurrences groupées, 8 224 interprétations exactes du texte et du
  certificat, 180 corruptions de certificats refusées.
- 108 anciennes lignes, 721 premières réponses, 4 256 départs du
  deuxième pli, 324 mutations rejetées.
- Rejeu de 324 payloads natifs dans le vrai navigateur : 371 objectifs,
  probabilités, badges, mains, commandes et absence de débordement
  identiques entre V75 et V76. Temps médian de rendu comparable
  (environ 20 ms sur ce corpus).
- 12 nouvelles saisies Chromium/WASM (dont RV9x/xx, rotations, cas
  MS, anciennes conditions et cas à chicane). Parcours modal,
  pertes chiffrées, grisé, retour arrière, fermeture/réouverture,
  effacement testés sans erreur JS.

## Deuxième échantillon et sécurité

Le second échantillon a produit 637 résultats, 52 de la voie partielle,
585 de la voie complète, 833 objectifs intermédiaires et 1 004 objectifs
affichés. Le premier en avait 311 / 371 (25 partiels, 299 complets).
Aucun échec de calcul dans les deux campagnes. Au total : 961 saisies
distinctes, 1 144 objectifs intermédiaires, 1 375 objectifs affichés.
Rejoués dans le navigateur, les 961 payloads conservent les valeurs,
badges, commandes et mains ; aucun débordement ni erreur JS.

Sur les deux corpus, le contrôle du texte des conseils anciens inclut
les objectifs à 100 % effectivement affichés (MS) : 532 conseils,
dont 58 MS, 3 638 réponses au premier tour, 21 668 départs au second,
1 596 mutations rejetées. Les 301 certificats groupés ont été vérifiés
sur 32 416 interprétations d'allocations, 903 mutations de certificats
refusées. Les formules exactes qui précédemment n'affichaient plus
qu'un compteur (10 occurrences au total) sont toutes visibles désormais.
Sur le second corpus, 35 occurrences « D sec » et 19 « D placé »
corrigées en plus de celles du premier.

Le plancher naturel des maniements a fait l'objet d'une preuve
indépendante sans appel au moteur : `audit_natural_floor.py` a comparé
le jeu fixe naturel contre le partage extrême et contre TOUTES les
répartitions adverses, défenses obligées de fournir. 961 teneurs,
84 320 allocations, 990 204 états examinés. Les deux planchers
coïncident pour tous les cas testés ; les 228 objectifs à 100 % au-dessus
du plancher naturel sont cohérents avec les badges MS réellement affichés
(59 puis 169). Les lignes du moteur et le cache numérique sont inchangés.

**Limite identifiée** : dans 7 objectifs du second échantillon, une
ancienne courbe partielle ne contient pas la carte de départ exacte
et plusieurs petites cartes ne sont pas strictement équivalentes.
La V75/V76 le signale honnêtement plutôt que d'inventer une carte.
La solution de fond relève de la transmission de cette métadonnée
depuis le témoin exact ; chantier séparé de la présente refonte
rédactionnelle. Aucun échec des preuves de conseils reconstruits
ni des conditions groupées dans les deux corpus n'a été détecté.
La recette n'est pas une preuve d'exhaustivité de l'application.
Safari/iPhone physique non testé, comme demandé.

Migration V75 → V76 : un résultat exact déjà présent dans le cache
est rappelé en 0,615 s sans recalcul ; les pourcentages restent
identiques et les conditions longues sont visibles après mise à jour
du Service Worker. Les quatre scripts d'audit sont volontairement
hors des ressources nécessaires à l'application.
