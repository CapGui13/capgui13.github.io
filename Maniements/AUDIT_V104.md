# Audit V104 — cartes possibles pendant le calcul du guide

Base V103, 9ab2d8ffe3f2ae3565bf090a00933abcd48321b0.

## Défaut constaté en utilisateur

D9 / V87532, objectif 4, une place vacante chez Ouest et quatre
chez Est. Après un départ de la main longue et une carte d'Ouest,
la dernière place disponible d'Ouest est consommée : toutes les quatre
autres cartes manquantes sont nécessairement chez Est. Pendant le temps
de calcul de la suite, V103 les réaffichait comme possibles chez Ouest
avant de les griser à nouveau. Le défaut apparaissait également au
retour sur un historique non mémorisé. Le moteur exact n'est pas en cause.

## Correction

Rejouer les observations publiques de la teneur concrète pour compter
les cartes extérieures encore non observées, les places déjà consommées
et les chicanes. Un état compatible doit disposer de capacités non
négatives dont la somme couvre les cartes encore dehors. Pour une
carte extérieure non jouée quelconque, l'affectation à un défenseur
est alors possible si et seulement si ce défenseur dispose encore
d'une place non condamnée par une chicane. Les places vacantes
sont des capacités maximales (les cartes hors couleur complètent
les autres places) ; l'argument ne requiert pas de stratégie ou de
pondération probabiliste. En mode normal, utiliser les deux capacités
de treize cartes ; les mêmes contraintes de chicane s'appliquent.
En cas de saisie incompatible, ne pas projeter une table erronée.

Le compteur des plis et les cas arithmétiques acquis/impossibles
(peu de cartes restantes) peuvent également rester exacts pendant
le calcul. Aucun conseil, aucune fraction stratégique ni état de
garantie conjointe provenant de l'ancien historique n'est propagé.
Les boutons de jeu restent désactivés pendant l'évaluation. Le
moteur et le cache exact des guides ne sont pas modifiés.

## Contrôles

- 81 teneurs orientées, 143 304 prévisualisations (71 652 avances et
  autant de retours), 130 776 dans le modèle des places vacantes,
  17 192 en moyenne, 2 793 fins de jeu. Oracle indépendant par énumération
  de 741 018 affectations compatibles avec répétitions ; comparaison
  simultanée avec le filtre de croyance natif du solveur. 4 855 états
  de prévisualisation V103 présentaient des cartes impossibles comme
  possibles avec places vacantes. V104 concorde exactement avec
  l'oracle dans tous les cas. 1 434 états déjà confirmés préservés,
  sept mutations incompatibles rejetées.
- Chromium réel, réponse du Worker volontairement retenue après
  réception pour inspecter la prévisualisation : cas D9 ci-dessus
  à 375 et 1280 px. V103 : 0/4 cartes grisées pendant le calcul,
  4/4 après ; V104 : 4/4 immédiatement et 4/4 après. Retour arrière
  et fermeture/réouverture exacts, aucun déplacement des emplacements,
  aucune ancienne probabilité affichée, aucune erreur JS.

## Reproduction

audit_v104_preview.py, audit_v104_projection.cjs,
audit_v104_browser.cjs avec Playwright/CHROMIUM et les répertoires
baseline-site/candidate-site, serveur port 18874.

- 514 charges réelles (512 hybrides et deux natives) : HTML des
  objectifs intégralement identique. Recette des trois modes
  sécurité conjointe, places vacantes [3,5], moyenne : 48 retours/rejeux
  exacts sans demande supplémentaire, 24 retours synchrones (23 sous
  25 ms). Migration réelle V103 → V104 : deux entrées IndexedDB
  conservées, cache d'une autre application intact, réouverture et
  résultats identiques hors ligne.
- Pas de test physique iPhone. Les scripts complémentaires
  audit_v104_render.cjs (corpus render-corpus.jsonl de V101),
  audit_v104_special.cjs et audit_v104_migration.cjs (copie de
  baseline-site sous migration-site) reproduisent ces contrôles.
