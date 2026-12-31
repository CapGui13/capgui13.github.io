# Audit V105 — nommer les deux cartes de la vraie fourchette

Base V104, commit 2e01a1cbb83812f82e802db6f4e0070445b8abd0.

## Exemple réel

RDV1082 / 3, 4 levées : probabilité exacte 799/805 (99,25 %).
V104 : « Au premier tour, jouer petit vers la fourchette RDV10-8 ;
prendre si possible selon le parcours guidé ; fournir petit sur défausse
du premier adversaire. »

La table exacte des réponses montre que seuls le 8 et le Roi servent
à prendre : le 8 sur une petite, le Roi sur le 9, la plus petite carte
sur l'As ou une chicane. Les autres honneurs sont conservés.
V105 : « Au premier tour, jouer le 3 vers la fourchette R-8. »
Puis exception explicitement indiquée : « Si le premier adversaire
défausse : fournir la plus petite carte. » L'As ne peut être couvert ;
la suite du deuxième et du troisième tour demeure intégrale.

## Règle générale

Réutiliser la projection exacte déjà employée pour les anciens
témoins lorsqu'une explication moderne contient une fourchette
verbeuse (même si la main de destination dépasse deux cartes).
La carte de départ et la table de toutes les réponses du premier
défenseur, chicane comprise, doivent être identifiées sans ambiguïté.
Exiger également une table exhaustive des départs/observations
du deuxième tour. Les deux rangs nommés sont effectivement
joués par la politique ; chaque exception au jeu économique
est conservée. Ne remplacer qu'une formulation actuelle plus
longue que la proposition, exceptions comprises. Préserver
tous les textes ultérieurs et tous les cas spéciaux existants.

## Preuves

- 514 charges réelles (512 hybrides et deux natives) comparées.
  81 conseils de premier tour raccourcis sur 66 teneurs
  orientées, dont 78 objectifs ont leur orientation inverse
  dans le corpus. Six formes : A-V (31), A-10 (21), A-D (13),
  A-9 (8), R-8 (6), A-8 (2). 11 171 → 9 234 caractères
  pour les paragraphes modifiés, soit −17,3 %.
  Tout le reste du HTML des objectifs est strictement identique,
  y compris les conditions, probabilités, badges, suites
  du deuxième tour et ensuite (30 lignes contiennent « puis »).
- Oracle Python indépendant : lecture du texte réellement affiché,
  comparaison de chaque réponse aux 531 observations admissibles
  du premier défenseur, dont 81 chicanes ; énumération de 5 888
  répartitions, 2 943 gagnantes. Poids du certificat exact
  restaurés par combinaisons binomiales. Pour chaque branche
  certifiée, le solveur natif non modifié prouve la faisabilité
  de la suite après le départ **et** la réponse indiquée,
  sur les 10 477 couples observation/répartition gagnante.
- 486 mutations de certificat rejetées (réponse manquante ou
  dupliquée, incohérence entre les tables, siège erroné, observation
  du deuxième tour manquante ou dupliquée).
  81 projections génériques contrôlées ; aucun singleton
  générique arbitrairement précisé dans le nouveau texte.
- Recette Chromium réelle A/B à 320, 375 et 1280 px :
  RDV1082/3 et inverse (4), ARD1032/4 (5), ARV/4 (3),
  RDV108x/x (4, garantie conditionnelle 100 % avec 7, sinon
  99,25 %), R9/AXxxxx (4, 6 et 7). Les résultats et les badges
  sont inchangés, 72 états du parcours identiques sur jusqu'à
  trois plis joués (dans RDV1082/3, le 3, le 9 adverse puis le Roi
  sont effectivement joués), aucune erreur JS ni débordement.
  Les trois modes sécurité conjointe, places vacantes [3,5]
  et moyenne ont chacun réussi les retours/rejeux exacts :
  48 reprises sans demande supplémentaire, 24 retours synchrones.
  Migration service worker V104 → V105 : deux entrées IndexedDB
  préservées, cache d'une autre application intact, réouverture
  hors ligne et résultats identiques. Pas de test physique iPhone.

## Reproduction

audit_v105_compare.cjs (corpus render-corpus.jsonl de V101 et
Playwright/CHROMIUM, port 18876), audit_v105_proof.py (changes.json
issu du précédent), audit_v105_guards.cjs (port 18878),
audit_v105_actual.cjs (port 18877), audit_v105_migration.cjs et
audit_v105_special.cjs (port 18879, copie de baseline-site sous
migration-site). Les scripts utilisent les répertoires
baseline-site/candidate-site des deux versions exactes.
