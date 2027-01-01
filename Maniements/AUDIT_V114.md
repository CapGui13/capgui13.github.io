# V114 — expliciter le coup de sonde de DVxx / Axx

V113 donne, pour trois levées : As en sonde, puis petit vers DV.
Cette description est incomplète quand le Roi est intercalé : jeter
un honneur sous le Roi peut coûter le seuil. Sur DV23/A45 avec R6 en
Ouest et 10987 en Est, la ligne optimale assure 3, mais fournir V sous
R au deuxième tour permet à l'adversaire de limiter le déclarant à 2.

La rédaction complète est : si R tombe sur l'As, encaisser D-V ;
sinon petit vers D-V, laisser passer R intercalé, mettre V sinon.
Si V gagne et R est encore dehors, renouveler l'impasse vers D
au troisième tour, en laissant encore passer R intercalé. Encaisser
ensuite les honneurs restants et la longueur si le partage le permet.

Périmètre strict : objectif 3, DVxx/Axx dans les deux orientations,
quatre petites distinctes dans 2–7, même certificat 7173830/10400600
(68,9751553 %). Les cas avec 8/9 et les autres seuils conservent leurs
preuves et conseils. Aucune modification du moteur, des courbes, des
conditions, de la sécurité, des données ou du guide exact.

## Vérification

- 180 orientations (90 réalisations × 2) au TargetSolver natif :
  meilleur masque, condition R placé ou R sec derrière ou 3/3,
  et départ de l'As certifiés ; aucune exception.
- Politique indépendante, 5 760 répartitions adverses et leur rotation :
  toutes les actions adverses légales ; décisions sur seules mains
  déclarantes et observations publiques, sans connaître celles des
  adversaires. Réussite exactement selon le masque et la fraction.
  La politique modifiée qui gaspille un honneur sous R perd dans
  1 890 des répartitions auparavant gagnantes (décompte non pondéré,
  une orientation). Contre-exemple concret ci-dessus.
- Recette A/B Chromium sur la vraie application, 3 largeurs, notations
  x, mains inversées, voisins 8 et autre objectif. Objectifs, chiffres,
  état initial du guide, HTML des voisins exclus inchangés.
- Migration V113→V114 : deux anciens enregistrements conservés,
  cache d'une autre application intact, lecture hors ligne, nouveau
  conseil et notes tactiques existantes accessibles, aucune erreur JS.

Reproduction : scripts audit_v114_dv_native.py et audit_v114_dv_policy.py
depuis le dossier parent contenant base/Maniements (V113). Le navigateur
utilise base-site/Maniements (= V113) et candidate/Maniements (V114),
serveur parent 18914 ; migration 18915 avec copie de base dans
migration-site/Maniements. CHROMIUM/NODE_PATH selon environnement.
