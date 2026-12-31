# Audit V106 — objectif perdu après une chicane et garantie conditionnelle

Base V105, commit 0ac2a057d62158ff7d644314ef4eec0c3e58f0ea.

## Deux défauts reproduits en utilisateur

- AR8743 / D5, cinq levées : V105 disait « sinon, suivre le parcours
  guidé » sous le troisième tour, quand un défenseur avait défaussé
  au premier pli. Sur tous les premiers plis compatibles avec ce
  départ (As, 5 de l'autre main), les cinq levées sont alors
  impossibles. V106 le dit immédiatement, et si les deux adversaires
  ont fourni, indique Dame au deuxième tour puis Roi au troisième.
  Même problème dans la ligne ordinaire R9/A107654 pour cinq levées :
  V105 recommandait l'As au deuxième tour après une chicane, alors
  que le seuil supérieur est perdu. La garantie de quatre du maniement
  conjoint recommandé reste distincte et n'est pas touchée.
- D10964x / 5 pour deux levées : le texte certifié « 100 % avec
  le 7 ; sinon 94,88 % » se trouvait à l'intérieur du détail
  d'une ligne alternative, après le maniement conjoint recommandé.
  Désormais la condition s'applique visiblement à l'objectif,
  au-dessus des deux stratégies ; le comparateur et les mains
  saisies ne changent pas.

## Preuve et portée

Une fois un défenseur chicane, l'affectation de toutes les cartes
encore dehors est connue. La preuve utilise le départ et les
réponses du premier tour certifiés, puis **toutes** les observations
légales avec chicane du premier ou du dernier adversaire.
Une petite récursion bornée du côté de l'affichage calcule la
possibilité d'atteindre le seuil sur les cartes restantes, en
respectant le choix du départ (communications supposées), les
cartes obligatoirement fournies, l'ordre des décisions et la défense
optimale. Le maximum est calculé après le premier pli effectivement
joué, non à partir du seul masque d'un témoin de réussite.
Limite 30 000 sous-états par preuve, mémo borné à 128 certifications ;
si une donnée n'est pas prouvée, conserver le texte précédent.
Pas de modification du moteur, des scores, des courbes ou du guide.
Ne pas projeter une impossibilité d'un représentant sur une saisie
générique ni réécrire les textes des garanties conjointes.

Seules les branches pédagogiques correspondant exclusivement à
la chicane identifiée, ainsi que le renvoi ambigu du troisième
tour ci-dessus, sont remplacées, et les autres instructions
restent intactes. Le déplacement de la garantie conditionnelle
est indépendant de ces preuves et ne change aucun certificat.

## Contrôles

- 616 objectifs distincts orientés à probabilité strictement
  comprise entre 0 et 100 %, 7 352 historiques du premier
  pli après une chicane, évalués par Dictionary.playguide natif
  non modifié. Correspondance exacte de la nouvelle preuve dans
  les 616 objectifs (366 : au moins un côté systématiquement
  impossible, 294 : les deux côtés). 3 080 mutations ou cas
  génériques refusés. Temps cumulé de projection 215 ms environ
  sur ces 616 objectifs dans Chromium, pas de gain de vitesse
  revendiqué.
- 514 charges réelles (512 hybrides et deux natives) :
  dix objectifs corrigés, cinq teneurs et leurs inverses.
  Tous les autres rendus d'objectifs strictement identiques.
  Inspection des différences : six cas de branche commune
  chicane, deux branches avec dernier adversaire chicane seulement,
  deux suites du troisième tour ; aucune autre ligne modifiée.
- 1 118 saisies génériques/materialisations représentatives
  dérivées des charges réelles, 96 objectifs à garantie
  conditionnelle : deux repositionnements observés (D10964x/5
  et inverse), 94 identiques. La comparaison retire le bloc
  conditionnel et vérifie l'égalité octet pour octet de tout
  le reste, garantie et probabilités comprises. Le bloc a
  strictement le même contenu.
- Audit indépendant complémentaire du plancher naturel :
  9 034 497 configurations orientées génériques (cartes précises
  et x de toutes tailles), énumération C++ des affectations
  compatibles et des politiques classiques de jeu en tête
  avec déblocage. Le plancher V105 concorde exactement avec
  le minimum sur toutes les réalisations ; aucun changement
  de plancher nécessaire.
- Six recettes Chromium réelles A/B à 320/375/1280 px :
  AR8743/D5 (5 levées) et inverse, R9/A107654 (5),
  D10964x/5 (2) et inverse, R9/AXxxxx (4). 72 états du parcours
  identiques, premier pli véritablement joué avec chicane et
  objectif impossible dans le premier cas et son inverse,
  garde MS et pourcentages identiques, aucune erreur JS,
  aucun débordement. 48 reprises/rejeux exacts sans demande
  supplémentaire en sécurité conjointe, moyenne et places
  vacantes ; 24 retours synchrones (24 sous 25 ms).
  Migration service worker V105 → V106 : deux entrées IndexedDB
  préservées, cache de l'autre application intact, réouverture
  hors ligne et résultats identiques. Pas de test physique iPhone.

## Reproduction

audit_v106_native.py (corpus render-corpus.jsonl de V101, produit
void-findings.json), audit_v106_proof.cjs et audit_v106_compare.cjs
(Chromium/Playwright, port 18881), audit_v106_generic_inputs.py
(produit generic-corpus.json), audit_v106_generic.cjs (port 18882),
audit_v106_actual.cjs (port 18883), audit_v106_migration.cjs et
audit_v106_special.cjs (port 18884 ; copie de baseline-site sous
migration-site), audit_v106_floor_inventory.cpp (g++ -O3).
