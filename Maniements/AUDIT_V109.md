# V109 — Ne plus conseiller une carte déjà fournie

ARV / 4 pour 3 levées : V108 pouvait conseiller « tirer le Roi puis le Valet »
alors que le Valet a perdu le premier pli. L'objectif est alors impossible :
il reste au plus deux tours de couleur. R104 / 5 pour une levée : demander
encore le Roi après l'avoir encaissé est superflu, l'objectif est atteint.
Pour ADV1097652 / 3, 9 levées, une branche conseillait également un 9 déjà
joué alors que le premier pli avait été gagné. La table complète certifie
au deuxième tour l'As si le 2 ou le 9 a été joué, le 5 si le 8 est tombé
(sinon le 9), dans cet ordre. Il ne s'agit pas d'une modification du solveur.

## Preuve et portée

Le filtre vérifie l'intégralité des observations du premier pli et des
réponses alliées, la teneur concrète, le seuil 1 ou le maximum des longueurs,
et une liste moderne de conditions analysable. Il détecte uniquement les
instructions littérales de tirer, présenter ou jouer un rang (éventuellement
puis un deuxième). Sur tous les cas non terminaux, les actions de la liste
restent exactement identiques avant/après projection, sauf contradiction
physique qui impose le retour à la table certifiée des départs du deuxième
pli. Les cas sans preuve complète sont inchangés. Pour l'objectif égal à
la plus grande longueur, après une perte il reste au plus maximum−1 tours.
Pour l'objectif 1, après une victoire il est atteint. Aucun conseil nouveau
sur l'inconnu, aucune projection vers une teneur générique, ni modification
de la sécurité conjointe.

Sur 514 résultats de référence (corpus des campagnes précédentes), 82
objectifs avaient des branches mixtes gagné/perdu au premier pli et une
liste lisible. 42 conseils contradictoires, dont 40 résolus en signalant
l'état terminal ; les deux orientations du cas ADV1097652 / 3 nécessitaient
la table certifiée. 738 observations où une carte déjà jouée était nommée ;
736 terminales et deux non terminales. 1 928 observations exhaustives pour
ces 42 objectifs et 908 appels natifs indépendants : 894 états terminaux
avec fractions 0 ou 1 et 14 départs de continuation optimaux vérifiés.
Tous les autres rendus d'objectifs sont identiques, y compris conditions,
badges, boutons et garanties. Le passage par un état terminal est explicite
uniquement quand la formulation ancienne contenait une contradiction.

Reproduction : préparer `site/Maniements` à la révision V108, `candidate/Maniements`
à V109, et `render-corpus.jsonl` avec les 514 résultats de référence (voir
`audit_render_corpus.py` et les précédentes recettes). Depuis le répertoire
parent, lancer l'audit JS sur Chromium avec `CHROMIUM` et `NODE_PATH` appropriés
et serveur HTTP sur le port 18891, puis `python audit_v109_native.py`.
La recette réelle utilise les deux chemins sur 18892 ; la migration, un
répertoire `migration-site/Maniements` V108 et les deux actifs V109 dans
`release/`, sur 18893. Les données de preuve `audit_v109_findings.json`
sont le résultat du détecteur, nommé `played_findings2.json` par le script.

Recette réelle Chromium : cinq confrontations V108/V109 aux largeurs 1366,
375 et 320 px ; quatre conseils corrigés (ARV/4, R104/5, ADV1097652/3
et inversion), R9/AXxxxx objectif 4 strictement identique. Mêmes intitulés
et probabilités des objectifs, états initiaux du guide byte-identiques,
aucun débordement horizontal ou erreur JS. Migration V108→V109 : deux
records IndexedDB préservés, cache d'une autre application intact, nouvelle
formulation réutilisée hors ligne, garantie conditionnelle et exemple V108
toujours disponibles. Pas de test physique iPhone. Les deux actifs modifiés
sont index.html et sw.js ; moteur, transport, archive, safety et spot-alerts
inchangés.
