# Audit V103 — passage immédiat au tour du défenseur

Base V102, commit 185963c003bb3299485e68ee8a7553b3bcd2db8f.

## Diagnostic

V102 restaure les états certifiés déjà visités. Il restait cependant un
calcul redondant après chaque choix inédit du déclarant. Exemple AV975/84,
4 levées : A est un départ de valeur certifiée égale à 0 ; lors du tour
d'Est, la valeur pouvait momentanément rester non déterminée car le budget
optionnel de 200 ms du solveur était dépassé.

## Justification

Dans le moteur inchangé, la valeur d'un coup du déclarant est le maximum
pondéré de la frontière de l'état enfant, avec l'objectif restant ajusté
des levées gagnées. Lorsque l'enfant est au tour d'un défenseur, le pli
n'est pas terminé et ce coup ne modifie ni les cartes observées chez les
adversaires, ni les chicanes observées, ni le numérateur ou le dénominateur
du certificat correspondant au coup exact.

Dans le modèle ordinaire (sans places vacantes), toutes les répartitions
des cartes non observées entre Est et Ouest restent admissibles, sous
réserve des chicanes déjà constatées. Une carte extérieure non jouée est
possible des deux côtés sauf si un défenseur a montré out ; dans ce cas elle
est possible uniquement de l'autre côté. La chicane du défenseur actif est
légale dès lors qu'une répartition compatible ne lui laisse aucune carte :
impossible si l'autre défenseur a déjà montré out et qu'il reste des cartes
extérieures. Cette propriété ne dépend pas du choix d'une politique
défensive particulière.

Le correctif ne s'applique qu'au passage déclarant → défenseur après un
choix explicitement certifié, avec historique confirmé identique, sélection
exacte siège/carte, cartes possibles et chicanes concordantes, fraction
valide, teneurs concrètes, et objectif positif ordinaire. Tous les autres
cas utilisent le même Worker ou le cache V102. Le résultat projeté est
mémorisé comme état exact. La probabilité est celle du coup réellement
joué, y compris les coups rouges. Après une observation du défenseur,
aucune ancienne fraction n'est propagée.

## Contrôles indépendants

- 20 000 états denses et 21 924 états diversifiés, 58 teneurs orientées
  distinctes. Pour chaque coup, le solveur natif calcule directement la
  frontière de l'enfant correspondant à la carte réellement choisie
  (y compris les cartes équivalentes non représentatives), compare la
  fraction exacte au certificat du parent ; un second oracle énumère
  toutes les affectations compatibles des cartes extérieures.
- 287 861 répartitions énumérées (avec répétitions entre états),
  4 175 chicanes forcées côté déclarant, 4 309 cas où la chicane du
  défenseur est exclue, 1 131 fractions non triviales, 910 choix moins
  bons. 83 846 mutations de garde refusées (mauvais historique, valeur
  absente/non certifiée/incorrecte, mode spécial, carte irrégulière).
- 460 appels indépendants à Dictionary.playguide sur les mêmes 58
  teneurs : 458 fractions présentes égales et deux absentes récupérables ;
  toutes les autres données du résultat strictement identiques.

## Recette navigateur

Chromium réel, 12 cartes jouées par parcours, choix réels dans le
diagramme, fermeture/réouverture et retour arrière. Les réponses et
fractions existantes sont identiques, avec trois fractions auparavant non
déterminées désormais immédiatement disponibles. Aucun débordement,
aucune erreur JS. Les 7 parcours de référence :

| Teneur, objectif | Largeur | Demandes V102 | Demandes V103 |
| --- | ---: | ---: | ---: |
| AV975 / 84, 4 | 375 | 12 | 6 |
| 84 / AV975, 4 | 1280 | 12 | 6 |
| R9 / AXxxxx, 4 (chicane adverse) | 1366 | 12 | 6 |
| AXxxxx / R9, 4 (chicane adverse) | 320 | 12 | 6 |
| ARD1032 / 4, 6 | 1280 | 12 | 6 |
| D9 / V87532, 4 (alternative ordinaire) | 375 | 12 | 6 |
| D962 / 3, 1 | 375 | 12 | 6 |
| Total | | 84 | 42 |

Les demandes du passage au défenseur sont évitées ; aucune optimisation
de temps du calcul après observation adverse n'est revendiquée.
Le test D9 nécessite d'attendre le résultat complet puis d'ouvrir la
ligne alternative ordinaire ; une première recette a échoué sur la
visibilité du bouton, pas sur la projection du moteur.

Modes spéciaux inchangés : sécurité conjointe, places vacantes [3,5],
moyenne, 48 reprises/rejeux exacts sans demande supplémentaire, 24
retours synchrones (23 sous 25 ms). Changement d'objectif et de teneur,
reprise du même historique et fermeture pendant une véritable demande
au moteur après observation adverse, sans mélange ni demande doublée.

514 charges réelles V101/V102 (512 hybrides et 2 natives) : HTML
des objectifs intégralement identique. Migration réelle service worker
V102 → V103, 2 enregistrements IndexedDB existants conservés, cache
d'une autre application intact, résultats hors-ligne identiques.

## Reproduction

audit_v103_oracle.py puis audit_v103_diverse.py (base engine.py intacte),
audit_v103_projection.cjs avec oracle-dense.json et oracle-diverse.json
(renommer oracle.json en oracle-dense.json), audit_v103_api.py.
Les scripts Chromium utilisent baseline-site et candidate-site, avec
dossier Maniements complet, Playwright et CHROMIUM. La recette de rendu
utilise le corpus render-corpus.jsonl de V101. La recette migration
copie index et SW de la version candidate dans migration-site. Pas de
test physique iPhone.
