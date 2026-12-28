# Maniements V70 — calcul principal et rédaction

## Calcul : optimisation exacte

Les trois changements portent sur des représentations internes, pas sur les règles du jeu :

- Élagage de la frontière : deux vecteurs distincts de même cardinalité ne peuvent pas s'inclure. Pour les grandes frontières, l'index teste d'abord les bits les plus contraignants ; toute domination éventuelle est vérifiée par inclusion entière. Le dernier groupe n'a plus besoin d'être indexé.
- Groupes de rangs : parcourir les cartes de la main considérée et détecter les coupures avec les rangs actifs adverses. Les groupes et leur ordre restent identiques.
- Départage des témoins : les fractions ont un même dénominateur positif. Comparer les numérateurs entiers conserve l'ordre, les égalités, et le départage final.

Les limites et le comportement de repli sur calcul non conclu ne sont pas modifiés ; aucune approximation ni courbe sans stratégie ne devient un résultat principal. Le format du stockage reste compatible.

### Mesures

Deux sessions Chromium de bureau (1280 × 900), moteur WASM local réel, V69 et V70 testées alternativement. Temps de la requête principale (hors délai de stabilisation de saisie).

- 21 paires de calculs : charge utile complète identique, hors temps de calcul. Zéro erreur JS constatée dans la session terminée.
- 19 paires hors cache quasi instantané : médiane 1,745 → 1,466 s (−16 %), somme 44,719 → 37,209 s (−17 %), 15/19 plus rapides. En écartant également les premières requêtes de chaque session : médiane 1,714 → 1,466 s (−14 %), somme 32,595 → 31,100 s (−4,6 %), 13/17 plus rapides. Quelques cas sont plus lents ; les temps sont sensibles à la charge de la machine.
- V9x/Rx : 9,184 → 5,115 s dans la première requête de la seconde session ; mesure incluant les effets d'échauffement. Profil natif du représentant J97/K2 : 6,79 → 4,96 s sous profileur.
- Équivalence exacte indépendante : 100 000 groupements, 240 jeux de vecteurs d'élagage (y compris les grandes frontières et les vecteurs non emboîtés), 3 000 listes d'ordonnancement de témoins.
- Cache de résultat V69 retrouvé sans nouvelle requête de calcul en 0,573 s après navigation vers V70 sur la même origine ; requête directe exacte avec ancien stockage acceptée. Remplacement d'une saisie pendant le calcul : l'ancien résultat ne réapparaît pas. Pas d'erreur JS.

## Pédagogie : décisions conservées, texte resserré

Les conditions sont normalisées par équivalence d'ensembles : une longueur et un placement de carte deviennent une expression plus naturelle ; les autres placements restent contraignants. Les actions identiques d'une liste ne sont fusionnées ou supprimées qu'après vérification de la décision obtenue pour chaque observation abstraite possible du premier pli (y compris les observations impossibles, ce qui rend le contrôle conservateur). Une grammaire inconnue reste inchangée. Les formulations bridge raccourcissent les conditions répétées dans une rubrique déjà consacrée au premier pli. Le départ en forçante n'est simplifié que lorsque toutes les réponses du témoin exact correspondent au geste indiqué.

Le calcul, le certificat, les réponses possibles et le parcours restent disponibles. Les conditions utiles, les choix de couverture et les nuances ne sont pas supprimés au seul motif que la phrase est longue.

- 30 combinaisons / 54 objectifs : mêmes probabilités, mêmes objectifs et badges MS. Nouvelle passe ciblée sur sept combinaisons, dont inversion. Pas d'erreur ni débordement constatés.
- Total des caractères affichés (titres/conditions inclus) : 19 404 → 17 718 (−8,7 %), moyenne 359 → 328 ; maximum 758 → 649. Les 11 conseils les plus longs sont raccourcis de 51 à 141 caractères ; 9 restent au-dessus de 500 caractères (contre 11), 19 au-dessus de 350 (contre 23).
- Exemple A98/DV765, 5 levées : 716 → 575 caractères. « Au premier tour, partir en forçante du Valet. » est certifié par les six réponses possibles au départ et le contrôle de l'honneur à couvrir.
- 143 472 assertions de grammaire et de décision ; 12 583 104 assertions d'équivalence des masques de conditions. Douze calculs natifs HTTP 200.

## Limites

Il ne s'agit pas d'une preuve exhaustive que tous les textes sont optimaux sur le plan rédactionnel. Les cas non reconnus conservent leurs détails et le parcours. La comparaison rapide V69 reste intacte ; iPhone physique volontairement reporté. Aucun service externe ni surcoût.

## Recette intégrée finale

Les deux changements réunis, le cache statique V70 et le moteur réel ont été soumis aux mêmes 30 saisies : 54 objectifs inchangés, mêmes probabilités et badges, aucun débordement ni erreur JavaScript. Les chiffres rédactionnels ci-dessus ont été reproduits exactement. Médiane saisie → résultat 1,763 s et maximum 7,133 s sur cette session. Cinq parcours supplémentaires : 40 cartes jouées, historique et effacement vérifiés, ouverture 0,153–1,853 s ; durée maximale d'un clic 0,120 s. R9/AXxxxx : comparaison à 98,04–100 %, retour arrière, réouverture et remise à zéro du parcours, retour navigateur, cartes impossibles et jouées, comparaison de preuve et repli WASM après corruption volontaire de l'archive, tous validés.
