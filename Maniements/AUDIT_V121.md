# V121 — guide de moyenne sur résultat partiel

Base V120 `dbac26a61f7d67e60c83f27fa71e3b82c6e6f994`.

V118 réutilisait déjà la moyenne et les valeurs des départs d'un résultat
complet ; après un résultat partiel, ouvrir le même parcours recommençait
le calcul natif de la racine alors que ces deux calculs optionnels avaient
parfois été achevés dans les détails avancés. V121 conserve seulement les
réponses finales exactes de ces deux opérations indépendantes, dans un
WeakMap propre à l'objet résultat, ses deux teneurs et sa génération. Un
nouvel essai invalide la preuve de ce calcul jusqu'à son achèvement.

Le maximum de la colonne des moyennes doit coïncider exactement avec la
valeur numérique indépendante retournée par `/api/joint`. Le moteur
utilise des scores entiers sur 10 400 600 : l'écart minimal de ce réseau
excède largement l'espacement des nombres JS représentables dans [0,13].
On n'arrondit ni n'estime un score ; la fraction utilisée est celle déjà
certifiée par `/api/departures`. Le garde existant exige la couverture
sans doublon de toutes les cartes légales des deux mains, les fractions
bornées et sur le réseau exact, et l'identité de son maximum. Le résultat
principal et ses seuils ne sont pas modifiés. Une preuve absente,
interrompue, malformée, contradictoire ou d'une autre génération conserve
le calcul natif ; mêmes exclusions de sécurité, places vacantes et
historique déjà joué. Le choix du joueur, sa suite, toutes les valeurs et
le mémo exact restent identiques. Aucun changement de moteur, transport,
clé de cache, schéma, données ou autre application.

## Recette reproductible

- `python audit_v121_mean_native.py native.json` appelle le moteur natif
  avec un cache de test vide par orientation : récupération des seuils,
  moyenne et départs (avant tout résultat complet), puis guide et résultat
  complet. `node audit_v121_mean_proof.cjs index.html native.json` :
  8/8 racines intégralement identiques, 278 gardes (y compris exclusions,
  mauvais dénominateurs, fractions/moyenne contradictoires, couverture,
  orientation, nouvel essai, génération obsolète). Le chemin complet V118
  et le garde V119 de planification restent identiques (12 tests).
- `audit_v121_mean_browser.cjs` : recette utilisateur réelle Chromium
  Worker/WASM sur base et candidate, contextes neufs, tailles 320/375/1366,
  deux orientations, x et chicane, moteur natif et hybride. Comparaison
  du résultat complet des états normalisés (l'ordre de présentation par
  rang est indépendant de l'ordre brut des choix du moteur), quatre cartes
  choisies de manière identique par rang et siège, choix éventuellement
  inférieur, chicane, annulation puis fermeture/réouverture. Aucune valeur
  simulée. Mesures du clic au premier état prêt, pas du calcul initial.

  | Teneur | V120 (ms) | V121 (ms) |
  | --- | ---: | ---: |
  | ARV / 4 | 2 564 | 171 |
  | 4 / ARV | 2 249 | 497 |
  | A98xx / R54 | 693 | 197 |
  | R54 / A98xx | 848 | 160 |
  | ARD10987 / - | 501 | 145 |
  | - / ARD10987 | 963 | 269 |

  Les six parcours et leurs mêmes choix/observations sont identiques.
  Six ouvertures du guide passent de six appels natifs à zéro ; total
  mesuré 7 816,6 ms → 1 438,3 ms (−81,6 %, moyenne 1 303 → 240 ms).
  Le temps de calcul de la moyenne et des départs n'est pas accéléré.
- `audit_v121_mean_stale.cjs` : les réponses numériques natives sont
  calculées réellement, puis la livraison des départs de la première
  combinaison est retenue jusqu'à la deuxième. La réponse obsolète
  n'affiche aucun ancien tableau ; une nouvelle réponse non livrée
  impose le parcours natif, avec la bonne orientation, 5/2, un seul
  appel et aucune erreur.
- `audit_v121_mean_migration.cjs` : en Chromium 320 px, passage du SW V120
  à V121 ; IndexedDB strictement identique avant/après, cache d'autre
  application intact, réponse hors ligne après réouverture et réutilisation
  des calculs existants : 5/2, aucune requête de guide et aucune erreur JS.

Pas de test physique iPhone. Les temps de calcul varient avec charge et
appareil ; le gain certain est l'élimination d'une demande de racine
redondante lorsque les deux résultats optionnels exacts sont disponibles.
