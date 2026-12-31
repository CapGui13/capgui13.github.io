# V110 — corriger immédiatement une carte pendant le calcul du pli par pli

## Défaillance et correction

V109 désactivait aussi Revenir en arrière et Effacer quand une observation
avait déclenché une évaluation. L'utilisateur ne pouvait pas corriger une
erreur avant le retour du solveur. V110 conserve les deux commandes lorsque
l'historique est non vide, mais bloque encore les nouveaux choix et la
relance durant l'évaluation. Le numéro monotone de demande ignore les
réponses arrivées hors ordre. Le préchauffage ne peut retenir qu'un état
initial exact, identifié par l'historique capturé, la génération et le
guide courant. Les anciennes continuations exactes peuvent rester dans
leur mémo propre. Le calcul démarré n'est pas interrompu ; cette correction
porte sur l'accès à l'interface et l'identité des états, non sur la vitesse
du solveur.

## Recettes Chromium

- A/B sur 6 configurations (ordinaire 1366, 375, 320 px ; sécurité 375 ;
  places vacantes 1280 ; moyenne 1366). Le test retient la réponse exacte
  après résolution native, sans fabriquer de probabilité. V109 bloque les
  deux commandes. V110 revient immédiatement au précédent état exact
  (91–153 ms dans la recette, incluant la commande navigateur), sans
  nouvel appel. Après un choix alternatif puis Effacer, deux réponses
  libérées en ordre inverse ne modifient pas l'état initial. La fermeture
  et la réouverture restaurent l'état initial ; l'ancienne continuation
  reste accessible sans nouvelle demande au solveur. Aucun débordement,
  aucune erreur JS.
- 5 confrontations réelles ARV/4 pour 3, R104/5 pour 1, ADV1097652/3 pour 9
  et orientation inverse, R9/AXxxxx pour 4 : HTML du conseil et entêtes
  strictement identiques, mêmes états initiaux après normalisation de
  l'ordre des choix par siège et carte (le code natif et la table certifiée
  peuvent les énumérer différemment, sans différence d'affichage).
- Sécurité, places vacantes et moyenne : 48 accès au mémo exact, 24
  retours exacts et 23 retours sous 25 ms de traitement JS.
- Changement d'objectif et de teneur, retour à la combinaison précédente,
  fermeture pendant une observation adverse et reprise sans second calcul :
  tous vérifiés. La recette tient compte du passage déterministe sans
  appel solveur du déclarant au défenseur introduit en V103.
- Migration V109 vers V110 : deux calculs IndexedDB conservés, cache d'une
  autre application intact, textes V109 et anciens certificats identiques
  en mode hors connexion, exemple V108 encore disponible.

Les deux seuls actifs de production modifiés sont index.html et sw.js.
Moteur, archive V3, preuves, transport, autres actifs et autres applications
inchangés. Pas de test physique iPhone. Pour reproduire, préparer
base/Maniements et candidate/Maniements à partir de V109/V110, et copier
V109 dans migration-site/Maniements. Servir leur parent sur 18895 avec
python -m http.server, puis lancer les cinq scripts audit_v110_*.cjs avec
CHROMIUM, NODE_PATH et MANIEMENTS_URL (candidate) configurés. Le script de
migration remplace seulement index.html et sw.js dans la copie de migration.
