# V111 — identifier le pli en cours

V110 conservait les cartes et le gagnant du pli précédent dans le diagramme
central lorsque les choix de départ du nouveau pli étaient déjà actifs.
Le diagramme, prévu pour le pli en cours, affichait donc un numéro périmé.
Le précédent pli reste intégralement visible dans l'historique compact.

V111 garde la quatrième carte et le gagnant visibles pendant le calcul.
Quand le prochain départ est disponible, affiche le nouveau numéro et ses
emplacements vides. À la fin de la couleur, le dernier pli reste affiché.
Le changement est limité à la projection du diagramme ; aucun changement
de choix, score, historique, géométrie des mains, moteur, certificat, cache
des calculs, ou autre application.

## Vérifications

- 6 confrontations Chromium A/B (R9/AXxxxx, son inverse, ARV/4,
  D9/V87532 en sécurité, places vacantes et moyenne maximale), 1366,
  1280, 375 et 320 px : 78 états identiques par version, soit 156 affichages.
- 2 confrontations supplémentaires jusqu'au dernier pli réel (ARV/4 et
  inverse), 320 et 375 px : 32 états identiques par version, soit
  64 affichages. Les 8 recettes vérifient que le quatrième rang reste
  visible durant l'attente de la réponse exacte, puis le diagramme
  correspond au pli courant, y compris au retour, au rejeu, à la fermeture,
  à la reprise et à Effacer. Les états du solveur, le compteur, les choix
  par rang et siège et l'intégralité du tableau historique sont identiques.
  Aucun débordement horizontal ni erreur JS.
- Migration V110→V111 : 2 résultats IndexedDB conservés, cache d'une autre
  application intact, lecture hors connexion et exemple V108 préservés.
  Aucun changement des formats de données. Pas de test physique iPhone.

Reproduction : préparer V110 dans base-site/Maniements et V111 dans
candidate/Maniements ; servir le parent avec python -m http.server 18895
puis lancer audit_v111_current_trick.cjs avec NODE_PATH et CHROMIUM.
Pour la recette terminale, servir sur 18897 et lancer audit_v111_terminal.cjs.
Pour la migration, copier V110 dans migration-site/Maniements, servir sur
18896, lancer audit_v111_migration.cjs ; il remplace seulement index.html
et sw.js dans la copie de migration.
