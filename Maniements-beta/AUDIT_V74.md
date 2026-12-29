# V74 — nouvelle recette joueur (PC)

## Origine

Recette utilisateur de la V73, réalisée dans Chromium à partir de la copie
vérifiée du produit publié (index public identique octet pour octet). 19
combinaisons saisies et 41 objectifs parcourus, dont des teneurs usuelles,
des variantes avec petites cartes, une chicane et des cas de sécurité.
Aucune erreur JS constatée. Quatre observations prioritaires : conseils
trop développés dans les cas simples, suite insuffisamment expliquée,
comparateur qui répète un résultat invariant, absence de perte numérique
au survol des cartes rouges.

## Comparateur

La ligne « aucune différence » répétait le pourcentage principal pour 32
des 41 objectifs parcourus (38 objectifs disposent du comparateur).
Suppression uniquement si la couverture est exacte et les deux bornes
égales après normalisation des valeurs discrètes. Le comparateur reste
visible quand la plage varie ou si la couverture est partielle (même si
l'échantillon est constant). L'exemple concret reste visible, utilisé
dans les conseils et le guide. Aucun nouveau calcul ni changement du
stockage.

- 87 assertions de rendu : limites 0/100, valeurs égales, résultats
  partiels, intervalles variables, résultat absent.
- Recette Chromium/WASM : 38 objectifs du comparateur dont 32 lignes
  supprimées et 6 plages intactes ; valeurs principales et badges des
  41 objectifs identiques à la V73.
- Navigation entre objectifs, fermeture/réouverture et retour navigateur,
  repli exact du Worker après corruption simulée de l'archive :
  fonctionnement contrôlé.

## Pli par pli

L'infobulle et le libellé accessible d'une carte rouge indiquent la perte
en **points de probabilité**, calculée sur la différence des deux
fractions exactes en nombres entiers avant arrondi. Le meilleur
choix et la valeur de la carte viennent de la même situation
publique. Si l'optimum n'est pas prouvé, si la fraction est absente,
invalide, ou si l'objectif est la moyenne, garder le texte qualitatif.
Pas de modification du moteur, de sa réponse, des couleurs, de la
géométrie du panneau ni de requête supplémentaire.

- 13 assertions : fractions absentes/incorrectes, égalité, seuil
  infinitésimal, coups optimaux, inconnus, défenseurs, moyenne.
- Chromium/WASM : 11 positions publiques, 24 pertes rouges vérifiées
  indépendamment avec des fractions, 47 autres cartes sans perte
  chiffrée, aucun plantage. R9/A107654, 6 levées, partir du 10 coûte
  6,78 points ; après 9/D, ne pas prendre de l'As coûte 27,13 points.
  Pour 4 levées, partir de l'As coûte 3,91 points, du R ou 9 coûte
  1,96 point. Inversion, carte rouge jouable, retour arrière, effacement
  et fermeture inclus.
- Viewports Chromium 320, 375 et 1366 px sans débordement ; pas de
  vérification physique Safari/iPhone, reportée conformément à la
  demande de l'utilisateur.

## Cache et déploiement

Migration V73 → V74 en Chromium : cache numérique de l'ancienne version
réutilisé, aucune nouvelle requête au moteur, rappel en 0,594 s sur le candidat intégré (0,513 s avant intégration rédactionnelle).
L'archive de preuves V2 est rappelée et le cache statique précédent
est remplacé dans la portée Maniements seule. Aucun changement de
l'archive des preuves, du moteur ni des valeurs numériques.

## Rédaction des maniements

### Tirer en tête seulement lorsque la ligne est réellement optimale

Pour une condition de partage seule, reconstruire une ligne naturelle
fixe (cartes les plus hautes depuis l'une des deux mains, fournir petit
de l'autre). Énumérer tous les placements adverses et toutes les
réponses possibles, puis comparer, allocation par allocation, les mondes
gagnants avec la condition existante. Vérifier aussi la fraction pondérée
exacte du moteur. Refuser toute teneur susceptible de nécessiter un
déblocage implicite ou dont la preuve est absente. Si la ligne est
certifiée, préférer « Tirer en tête » ou « Tirer l’As puis affranchir la
couleur ». ADxxx/Rxx : les conseils 4 et 5 levées se résument à « Tirer
en tête » ; les conditions respectives 3/2 ou 4/1 et 3/2 ne changent pas.

Double contrôle indépendant (Python) : 14 objectifs acceptés, 9 teneurs
concrètes, 352 répartitions, 18 240 ordres défensifs exhaustifs et 41
ordres de tirage des maîtresses. Aucun blocage ni écrasement de maîtresse ;
succès par répartition et fraction pondérée identiques aux certificats.

### Suites qui renvoyaient directement au parcours

Utiliser la table certifiée du premier pli et des départs du deuxième
pli. Vérifier son exhaustivité et recompiler les observations accessibles
au joueur, sans supposer de distribution cachée. Chaque condition courte
(et chaque cas de repli) doit correspondre exactement à l'action publiée
par le témoin. Si la liste courte n'est pas possible, conserver un aperçu
simple prouvé et le détail exhaustif replié dans une liste. Mentionner
explicitement qu'il s'agit du départ du deuxième pli : ses réponses
restent accessibles dans le parcours interactif. Les actions à venir
et conditions de réussite ne sont pas inventées ni extrapolées.

195 lignes de calcul distinctes examinées ; 15/15 anciens renvois
traités (14 plans courts et 1 liste complète repliée). 463 observations
publiques vérifiées indépendamment, 43 mutations/retraits de preuves
rejetés. Ce contrôle échantillonne des familles de cartes diversifiées ;
ce n'est pas une preuve de complétude de toutes les explications de
l'application. Dans le doute, conserver le conseil d'origine.


## Recette intégrée

Les 19 combinaisons / 41 objectifs de la recette joueur conservent leurs
valeurs et badges ; les 8 renvois génériques au premier pli passent à 0.
17 cas supplémentaires de la V73 conservent les probabilités, MS,
conditions de garantie et alertes de seuils cachés. Tous les contrôles
navigateur, comparateur, reprise du cache, repli Worker et guide sont
passés sur le candidat intégré.
Huit cas complémentaires (rotations, mains concrètes, et contre-exemple
de déblocage A / RD76543 dans les deux orientations) ont également
passé la recette Chromium. Le dernier conserve un conseil détaillé,
sans simplification abusive en « Tirer en tête ».
