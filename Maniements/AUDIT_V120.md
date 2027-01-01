# V120 — compléter la finesse au troisième tour avec 10 en main longue

Base : V119, commit `934bfdee66501c212d235d0b2963953aed43023f`.

Pour AD10x / Rxx, AR10x / Dxx, RD10x / Axx, objectif quatre levées,
V119 donne le résultat exact mais les conseils visibles ne guidaient pas
le cas de la chicane observée au troisième tour. Exemple AD102 / R53 :
tirer systématiquement As, Roi, Dame donne 871/1610 ; la politique
ci-dessous atteint 1961/3220, soit 60,90 %, au lieu de 54,10 %.
L'ancien résultat affiché était déjà optimal, seule l'explication
change.

## Politique certifiée

1. Tirer l'honneur de la main courte, fournir sa seule petite carte
   depuis la longue.
2. Tirer le plus gros honneur restant, conserver la fourchette
   honneur-10 et une petite carte dans la courte.
3. Si le défenseur derrière la fourchette a défaussé au premier ou
   deuxième tour et si V reste dehors, jouer petit vers honneur-10,
   couvrir V intercalé, mettre 10 sinon, encaisser la dernière carte.
   Sinon encaisser l'honneur puis le 10.
4. Condition exacte : V au plus troisième, ou V cinquième ou sixième
   devant la fourchette (sièges nommés selon l'orientation).

Le vérificateur indépendant fait jouer toutes les réponses légales
adverses, prend le minimum des levées et établit pour chaque monde
l'identité du masque de réussite de cette politique avec la condition
affichée. 3 choix de l'honneur court, 6 choix de la petite de la longue,
10 choix des deux petites de la courte : 180 réalisations, 11 520
répartitions indépendantes; rotation Est/Ouest. TargetSolver vérifie
l'optimum et la qualité du départ court sur les 360 orientations
(1961/3220). Le rendu applique cette politique seulement aux teneurs
prouvées (2–9), à la fraction exacte. Les 324 réalisations supplémentaires avec 8 et/ou 9 ont une politique fixe prouvée indépendamment ; elles ne sont affichées avec ce conseil que lorsque le solveur certifie la même probabilité optimale de 1961/3220. Pas de généralisation du maximum à ces réalisations sans ce garde-fou. Une autre
continuation équivalente du guide reste possible, puisqu'aucun moteur
ou témoin numérique n'est modifié.

Les anciennes données ne sont pas invalidées : moteur, transport,
certificats, identifiant IndexedDB, versions des clés, autres objectifs
et autres applications inchangés. Le service worker change de version
pour servir le nouveau texte.

## Recette
- `python audit_v120_valet_long.py --workers 6` : 360 orientations
  natives et 11 520 répartitions indépendantes, 269 s, OK ; contrôle additionnel de la ligne en tête sur les 11 520 répartitions, OK. Extension de la preuve fixe (avec 8/9) : 504 familles, 32 256 allocations, contrôles des deux politiques, OK.
- `audit_v120_actual.cjs` : navigation réelle Chromium A/B (variante
  inverse, x, tailles 320/375/1366, six cas de base), probabilité et
  deux racines de guide complètes identiques.
- `audit_v120_guard.cjs` : mêmes réponses natives figées rendues sur
  les deux versions, voisins 883/1610 et 399/460 identiques ; AD108/R53
  éligible à 1961/3220, et témoin d’une fraction différente inchangé.
- `audit_v120_migration.cjs` : migration SW, enregistrements exacts
  avant/après mise à jour et relecture hors ligne, garde du cache d'une
  autre application et des anciennes preuves. Pas d'iPhone physique.
