# V118 — parcours de la moyenne maximale

Base V117 : `315b68b2cd501b92e798dc10b98b844021d397be`.

Le parcours avancé de la moyenne faisait systématiquement calculer le
début du guide même si le résultat complet portait une colonne moyenne
certifiée pour chaque départ. De plus, chaque carte du déclarant
déclenchait un calcul natif avant de montrer les cartes adverses possibles.
Le moteur ne renvoie pourtant au tour du défenseur aucune fraction
stratégique pour la moyenne.

Le début est accepté exclusivement pour un résultat complet, avec
moyenne et fraction exactes cohérentes, couverture exacte des cartes
connues, fractions bornées par la longueur maximale et rapport
compatible avec le poids total des répartitions, maximum égal à
l'optimum indépendant du résultat. Les anciens résultats partiels ou
incomplets ont le même repli qu'avant. Après un choix exact, la
projection de possession et de légalité déjà certifiée pour les seuils
reste valable quel que soit le critère statistique. La fraction de
moyenne n'est pas assimilée à une probabilité ni reportée dans la
réponse du défenseur. Sécurité conjointe et places vacantes gardent
strictement le chemin natif ; une observation adverse réelle requiert
toujours le moteur ou son mémo exact.

## Preuves

- `audit_v118_mean_native.py` : 8 familles × 2 orientations, dont
  mains chicanes, choix optimaux et inférieurs, observations avec et sans
  défausse, deux plis. `audit_v118_mean_proof.cjs` compare l'objet de
  réponse complet (ordre des choix hors sémantique) à la réponse native :
  12/12 racines éligibles (4 racines incomplètes conservées en repli),
  224/224 transitions exactes et 1 228 tests de garde.
- Recette V117 rejouée : 12 racines, 72 transitions et 120 pré-affichages
  pour les seuils ordinaires, 20 états de pré-affichage (dont 10 places vacantes), inchangés. Le test historique V117 est actualisé pour comparer aussi les nouveaux chemins de moyenne, sans assouplir les gardes des places vacantes.
- Migration en Chromium : deux anciens enregistrements IndexedDB conservés à l’identique ; cache autre application intact, nouvelle version activée hors ligne. Notes de petites cartes, clavier X, avertissement objectif perdu, parcours chicane et retour arrière inchangés. Nouveau parcours de moyenne hors ligne, choix du déclarant et retour arrière vérifiés ; aucune erreur JS.
- Recette réelle Chromium A/B : 9 scénarios, 73 états comparés par version, largeurs 320/375/1366 px, deux orientations, x et chicanes, mode hybride et moteur de référence. Six racines exactes sont ouvertes sans requête ; les trois cas partiels gardent leur appel initial. Sur les sept parcours de huit cartes jouées, 9 requêtes de moyenne deviennent 4 ou 5 ; A/R et R/A, 5 deviennent 2. Au total 73 → 35 requêtes de moyenne (−52 %), objets natifs/choix strictement identiques, retour arrière, fermeture/reprise et remise à zéro identiques, aucun débordement ni erreur JS. Pas de test physique iPhone.

Commande : `python audit_v118_mean_native.py mean.json`, puis
`node audit_v118_mean_proof.cjs index.html mean.json`.

Recette Chromium : `node audit_v118_mean_browser.cjs` et `MEAN_ROOT_ONLY=1 node audit_v118_mean_browser.cjs`, servir base et candidate à partir du même serveur de test (voir variables du script) ; migration `node audit_v118_mean_migration.cjs`.
