# V119 — différer les départs automatiques pendant le guide

Base V118 : `59caa9cb2bb0425c2c048aa1a3ec9473321f6b47`.

Après le calcul facultatif de la moyenne, V118 lançait automatiquement
la comparaison des départs lorsqu'aucun tableau n'était visible. Elle
pouvait le faire alors que l'utilisateur avait ouvert le guide ou
démarré une autre analyse, occupant le même Worker. Une première
tentative de préemption immédiate a été **écartée**, car l'annulation
du Worker redémarrait le moteur même pour une moyenne courte.

V119 ne touche pas à la moyenne, à la stratégie ou au transport.
Seul le lancement automatique consécutif à une moyenne achevée est différé
pendant le guide, puis repris une fois à la fermeture explicite si le
panneau d'origine, la génération et les conditions du tableau sont
encore valides. Une autre tâche de premier plan n'est pas annulée
automatiquement. En l'absence de guide et d'autre tâche, l'enchaînement
est inchangé. Le bouton de calcul manuel reste disponible.

## Recette
- `node audit_v119_defer_proof.cjs candidate/index.html` : 12 gardes
  de planification, y compris changement de génération, panneau remplacé,
  tableau déjà disponible ou calcul actif, reprise unique et absence
  d'annulation d'une autre tâche.
- `audit_v119_defer_browser.cjs` : moteur local réel, calcul natif
  de la moyenne puis livraison de cette réponse retenue jusqu'à
  l'ouverture du guide par le test. Aucune valeur n'est simulée.
  Comparer l'ordre des demandes et les objets exacts, vérifier le retour
  arrière ; `AUDIT_REVERSE=1` teste l'orientation inverse.
- Preuves V117/V118 rejouées : 12/72/120 plus 20 variantes, 12/224
  et 1 228 garde-fous.
- `audit_v119_defer_migration.cjs` : actualisation du SW, conservation
  de deux enregistrements IndexedDB, cache autre application, fonctionnement
  du guide et notes hors ligne. Pas de test physique iPhone.

Résultat réel : ARV / 4 (1366 px) et 4 / ARV (320 px) avec objectif
3. Dans les deux orientations, V118 déclenche une requête de départs
pendant le guide, V119 aucune ; V119 en déclenche une seule après fermeture.
Les trois états de guide par orientation (racine 1/2, réponse du
défenseur et observation 12/25), le résultat statistique affiché et le
retour sont égaux A/B. Aucun message d'erreur JavaScript.
Le test de migration V118 → V119 conserve les deux enregistrements,
le cache externe et les notes/guide hors ligne. Le gain est l'absence
de travaux non souhaités durant le parcours, non un gain de vitesse
du solveur ni une promesse de temps de réponse uniforme.
