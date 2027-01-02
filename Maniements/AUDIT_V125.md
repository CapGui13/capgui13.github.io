# V125 — fourchette honneur-10 avec deux mains de quatre cartes

Base V124 `0904e998c7f0ff689baa5f76f498c24b4e1b084a`.

Dans AD102/R543, pour quatre levées, l'explication précédente cachait
le choix essentiel au troisième tour sous un détail et renvoyait au
parcours. La condition « premier adversaire » ou « dernier adversaire »
dépendait par ailleurs du départ témoin. La variante certifiée suivante
est plus simple : encaisser l'honneur isolé, puis le plus gros honneur de
la main au 10. Si le défenseur derrière cette main a défaussé au premier
ou deuxième tour et le Valet est encore dehors, jouer petit vers l'honneur
restant et le 10, couvrir le Valet ou mettre le 10, puis encaisser la carte
restante. Sinon, tirer l'honneur et le 10. Réussite exactement si V est
placé (quatrième et cinquième compris) ou au plus troisième derrière.

En particulier AD102/R543 : V en Ouest ou V au plus troisième en Est.
Le jeu en tête donne 169/230 (73,48 %) ; le maniement donne 399/460
(86,74 %, soit +13,26 points par rapport à la ligne en tête). La probabilité
optimale de l'application n'est nullement modifiée. Les rangs 8/9 sont
exclus : AD109/R876 présente par exemple 102/115, et même une fraction
égale n'autorise pas une généralisation à une famille non certifiée.
La projection exige les trois top honneurs, le 10 dans la main contenant
deux honneurs, quatre cartes de chaque côté, petites du 2 au 7 et fraction
exacte 399/460. Le guide existant peut choisir un autre optimum équivalent.
Aucun changement des mathématiques, du guide, des clés/cache ou de l'archive.

## Preuves

- 180 réalisations, 5 760 allocations indépendantes via l'évaluateur
  de politique publique V120 (toutes réponses légales adverses, sans
  accès à leurs cartes pour les choix du déclarant). Pour chaque allocation,
  succès égal à la condition ci-dessus ; 360 orientations TargetSolver
  indépendant, meilleur résultat 399/460 et départ de l'honneur isolé optimal.
- Rendu sur neuf payloads identiques : deux combinaisons natives complètes
  et deux courbes partielles réellement récupérées, deux rotations, deux
  voisines 8/9 (dont une avec même fraction), variante sept cartes V120,
  variante V113 et garde de fraction erronée. Quatre nouveaux conseils,
  cinq payloads inchangés. Le test historique V120 gardait précisément
  AD102/R543 comme voisin exclu du lot sept cartes ; la V125 traite maintenant
  cette famille distincte et son propre certificat complet.
- Migration réelle service worker V124→125, cache IndexedDB byte-identique
  juste après migration, cache autre application intact, nouvelle explication
  sur ancien résultat hors ligne ; deux témoins ARV/4 et AD102/R53 inchangés,
  guide moyenne 5/2 sans nouvelle demande de racine. Aucune erreur JS.
- Huit paires réelles Chromium 131 à 320/375/1366 px, six cas modifiés
  (les trois répartitions d'honneurs, rotations, x) et deux voisins inchangés.
  Mêmes probabilités, racines du guide exactes dans les deux orientations,
  aucun débordement/erreur JS. Pas de test physique iPhone.
- Guide réel deux orientations : V cinquième placé, adversaire derrière
  chicane dès le premier tour, le 10 gagne le troisième pli malgré V
  encore dehors ; 4 levées, toutes les cartes du déclarant optimales,
  retour arrière et remise à zéro identiques, racine 399/460 rétablie.
