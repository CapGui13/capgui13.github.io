# V113 — le troisième tour à huit cartes

Pour RD52/A1043 (objectif quatre levées), V112 indique les deux
premiers honneurs mais renvoie au parcours guidé pour la suite.
Le troisième tour est essentiel : si V n'est pas tombé, ne pas
tirer automatiquement A ; jouer vers A-10 et couvrir le Valet.
Le même principe s'applique avec A-R ou A-D ensemble et la
Dame-10 ou Roi-10 en face.

- Condition exacte de réussite de cette stratégie : V placé devant
  la fourchette, ou V au plus troisième derrière.
- Tirer séparément les deux honneurs du côté qui n'a pas le 10.
  Si le Valet est tombé, encaisser les deux cartes restantes.
  Sinon jouer petit vers l'honneur-10 ; mettre l'honneur sur V,
  le 10 sur une petite, l'honneur si le premier adversaire défausse.
- Restreint à la famille 4–4 avec trois gros honneurs répartis 2–1,
  10 avec le troisième honneur, et quatre petites cartes 2–7.
  Probabilité exacte 399/460 (86,7391304347826 %). Ne pas extrapoler
  aux 8/9 : le voisin A1023/RD94 est notamment exclu.
- Le texte change exclusivement pour cet objectif et cette famille.
  Aucun changement des valeurs du moteur, du guide, des caches de
  calcul, de la sécurité ou de la logique de calcul.

## Preuves

- TargetSolver natif : 540 familles orientées (3 répartitions des
  honneurs × 90 placements des petites cartes × 2 orientations),
  optimum 399/460 et certificat de condition exact pour chacun des
  deux départs du côté des deux honneurs. Aucune exception.
- Politique indépendante, toutes les actions adverses légales,
  décisions basées uniquement sur les mains connues et observations :
  270 réalisations et 8 640 répartitions, rotation E/O. Même condition
  et fraction. Aucun recours au solveur dans cette seconde preuve.
- A/B navigateur: cas représentatifs des trois fourchettes,
  orientations et notation x, tailles 1366/375/320. Comparer les
  objectifs, valeurs, état initial du guide et HTML des voisins exclus.
- Migration V112→V113 : contrôle des données préexistantes, cache
  d'une autre application et accès hors connexion.

Reproduction : dossier parent base (V112), base-site/Maniements
et candidate/Maniements. Exécuter audit_v113_valet_native.py et
audit_v113_valet_policy.py depuis ce parent ; servir le parent sur
18909 pour audit_v113_actual.cjs. La migration sur 18910 utilise
migration-site/Maniements (copie de V112) et remplace index/SW.
NODE_PATH et CHROMIUM désignent l'installation locale de Playwright.
