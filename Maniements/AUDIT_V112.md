# V112 — expliciter le bon maniement sur le Valet sixième

Dans AD64/R102 pour quatre levées, V111 donne les bonnes probabilités
mais prescrit au deuxième tour « jouer le 4 » ou « jouer le 6 » selon
la petite carte tombée, sans expliciter la fourchette Roi-10. Le lecteur
doit ouvrir le parcours pour comprendre pourquoi le partage 6–0 peut
être gagné. V112 expose la règle et l'exception, y compris en orientation
inverse et avec R-D ou A-R dans la main longue.

- Condition exacte : V au plus troisième, ou V sixième du côté de
  la fourchette (Est lorsque la main longue est en haut).
- Tirer le plus gros honneur de la main longue. Si le dernier adversaire
  défausse et V est encore dehors, jouer petit vers l'honneur-10 ; sinon
  tirer l'honneur de la main courte. Encaisser séparément les honneurs
  restants. La longueur rapportera le quatrième pli lorsque nécessaire.
- La preuve est spécifique aux mains 4–3, aux trois gros honneurs
  répartis 2–1, au 10 dans la main courte et aux petites cartes 2–7.
  Le voisin AD84/R102 donne 361/644, et n'est volontairement pas
  assimilé à 883/1610. Le texte des autres objectifs et teneurs reste
  inchangé. Le moteur, les caches, la sécurité, l'historique et l'archive
  V3 sont inchangés.

## Vérification

- 360 réalisations orientées : 3 répartitions des gros honneurs,
  60 placements concrets des petites cartes, 2 orientations.
  TargetSolver natif : maximum 883/1610 et certificat exact de la
  condition, pour chacun des deux gros honneurs de départ de la main
  longue. Aucun résultat n'est extrapolé à 8 ou 9.
- La politique explicite est validée indépendamment du solveur en
  explorant 11 520 allocations et toutes les cartes légales adverses,
  avec uniquement cartes propres et observations publiques, et rotation.
- Comparaison navigateur A/B : AD64/R102, inverse, RD64/A102 et
  ARxx/D10x ; voisins AD84/R102 et A1043/RD52 exclus. Les objectifs,
  probabilités et états initiaux du guide restent identiques. Les
  voisins conservent leur HTML exact. PC et tailles 375/320 simulées ;
  pas de test physique iPhone.
- Migration V111→V112 : deux anciens calculs conservés, cache d'une
  autre application intact, lecture hors connexion et exemple V108
  vérifiés.

Reproduction : préparer le dossier parent `base` (V111) et les deux
sites `base-site/Maniements` et `candidate/Maniements`.
`python candidate/Maniements/audit_v112_valet_native.py` et
`python candidate/Maniements/audit_v112_valet_policy.py`.
Servir le parent sur 18900 et lancer `audit_v112_actual.cjs` avec
NODE_PATH et CHROMIUM. La recette de migration utilise 18901 et
migration-site/Maniements (copie de V111) ; elle remplace index et SW.
