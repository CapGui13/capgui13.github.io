# V116 — signaler immédiatement un objectif mathématiquement perdu

Le parcours affichait parfois une probabilité exacte de 0 % sans la mention
« L’objectif est hors d’atteinte », jusqu'au prochain tour du déclarant.
L'état `unknown` d'un défenseur décrivait la seule borne arithmétique, même
lorsque le départ choisi ou le calcul natif avait déjà certifié un optimum
égal à zéro. Ex. ARV/4 pour 3 levées, départ du Valet : 0 % immédiatement.

La vue utilise désormais cette preuve exacte de zéro pour signaler le seuil
perdu, indépendamment du tour actif. La mention existante reste inchangée.
Une fraction absente, invalide ou non nulle ne suffit pas. Le mode moyenne
n'est pas concerné ; 100 % ne vaut pas « objectif atteint » avant réalisation
des levées. Le résultat et la politique du moteur, les caches, les choix et
l'historique demeurent identiques. Les cartes adverses restent jouables.

En mode sécurité, la mention s'applique exclusivement à l'objectif supérieur.
R9/A107654 pour 5 levées, 4 depuis l'As-10, chicane en Ouest, Roi en main
haute : le seuil 5 est perdu, mais le seuil 4 reste garanti. Le statut de
la garantie inférieure demeure affiché séparément, sans être modifié.

## Vérification

- 28 réalisations orientées (14 paires), 184 départs légaux au TargetSolver
  indépendant : 51 zéros prouvés dont le statut de défenseur était inconnu,
  125 valeurs positives, 8 fractions non abouties (jamais utilisées comme
  preuve). Les deux orientations du témoin de sécurité certifient exactement
  0 pour le seuil supérieur et la totalité du poids compatible pour le seuil
  inférieur (203490/203490).
- 12 contrôles du rendu de l'état exact/inconnu, bornes, fractions invalides,
  mode moyenne, réussi/impossible, et probabilité positive infime.
- Recette réelle Chromium A/B : 10 scénarios, 32 états exacts, départ erroné, annulation/rejeu, effacement
  et départ optimal, trois largeurs 320/375/1366, deux orientations,
  générique x et modes places vacantes et sécurité. Toutes les valeurs,
  actions et états du guide restent identiques. Aucune erreur JavaScript.
- Migration de V115 vers V116 : deux anciens enregistrements et cache d'une
  autre application intacts ; hors ligne, l'ancienne normalisation clavier
  reste opérationnelle, et l'objectif 3 de ARV/4 est signalé après V puis
  restauré après annulation. Aucun appareil physique testé.

Scripts `audit_v116_native.py`, `audit_v116_zero.cjs`,
`audit_v116_render.cjs`, `audit_v116_migration.cjs`. Les lancer depuis le
parent de base/Maniements, candidate/Maniements et migration-site/Maniements.
Serveurs locaux 18918, 18919 et 18915, CHROMIUM et NODE_PATH selon environnement.
