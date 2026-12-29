# V86 — Identifier la petite carte de départ lorsqu'elle compte

## Problème utilisateur

« Jouer petit vers… » est trompeur lorsque toutes les petites cartes de la main de départ ne donnent pas la même chance. Exemples réels : D4/987532 pour deux levées, départ du 5 certifié, départ du 7 seulement 96,09 % ; D9/A76532 pour trois levées, le 2 permet 100 %, les 5/6/7 donnent 98,04 %. Avec 107/AR62 pour trois levées, le départ du 6 rend l'objectif impossible. L'impact porte ici sur le **choix du départ** dans la même combinaison, non sur la possession hypothétique d'une intermédiaire.

## Correction généralisée, sans toucher au moteur

À partir de la table exacte de tous les départs déjà disponible pour le guide initial (V84), et uniquement si le témoin est identifié et optimal pour le seuil demandé, nommer sa petite carte au lieu de « jouer petit ». Ajouter une note concise sur les autres petites cartes de la même main dont la probabilité est strictement inférieure, groupées par valeur exacte. Un départ à 0 % est décrit comme rendant cet objectif impossible. Aucun changement de politique, de masque de garantie, de condition, de parcours ou de calcul. Ne pas supposer que les autres départs ex æquo suivent la même continuation. En cas de preuve absente, incohérente, d'ancien cache sans table, ou de contradiction dans le premier coup, conserver le texte antérieur. Les combinaisons génériques avec x gardent le rendu propre aux petites cartes non précisées : on ne généralise pas les rangs d'une réalisation à toutes les autres. Aucun recalcul imposé, table obtenue et vérifiée dans le chemin existant.

## Recette

- 345 résultats provenant de la campagne V85, cas ciblés (13) et cohorte indépendante de 150 combinaisons (seed 8641, 6 à 9 cartes déclarant, au moins deux petites dans une main). 148 objectifs dont le titre et le témoin pouvaient être évalués ; 13 observations avec note, 23 départs perdants, y compris les orientations inversées et quelques répétitions délibérées ; 6 cas nouvellement trouvés sur la cohorte indépendante (107/AR62, 105/RD762, 104/RD652, 5/V109872, V2/A9643, V10872/D3). Dénominateurs exacts, 78 mutations de preuve rejetées. `node audit_v86_precise_spots.cjs <corpus>`.
- Contrôle croisé indépendant des valeurs Rust brutes : 79 objectifs et 633 valeurs par départ (ciblés) ; 801 objectifs et 6266 valeurs par départ (indépendants) identiques exactement à l'interface Python. Aucun changement du moteur et aucun nouvel appel au solveur.
- Chromium en vrai : desktop 1366, 375, 320, quatre cas par format (D4/987532, D9/A76532, orientations inverses) ; note, titre, couleur rouge du départ inférieur dans le guide, absence de débordement horizontal et fermeture vérifiés. Cas 107/AR62 à 0 % après départ du 6 : texte et couleur du guide concordent. Ancienne réponse V85 injectée dans IndexedDB, inchangée octet à octet après rechargement ; D9/A765xx ne reçoit pas une note spécifique trompeuse.
- Le fichier `engine.py` reste strictement le blob V85 `1789c9db7c0871360efb3017ea0ddafd8a25b948`. Le schéma de cache et les probabilités restent inchangés. Nouveau cache statique uniquement.

Ce contrôle couvre une cohorte ciblée, non toutes les combinaisons ni toutes les suites du troisième tour.

Migration réelle V85 → V86 en Chromium : service worker V85 actif et cache statique présent, bascule serveur, mise à jour et activation de V86, suppression du seul cache Maniements V85, cache témoin d'une autre application intact, nouvelle formulation visible au rechargement. Résultat numérique sauvegardé sous V85 strictement identique après migration. PASS.
