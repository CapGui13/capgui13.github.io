# QPJB2 V5.0 — disposition et saisie clavier

## Demande du 30 décembre
À l'image de QPJB : juxtaposer la main et la séquence d'enchères sur ordinateur, placer le bloc des réponses en dessous et permettre la saisie au clavier. Sur les petites largeurs, garder la disposition empilée pour conserver des cibles confortables et éviter le débordement.

- Main et enchères côte à côte dans le bloc supérieur (≥700 px). Questions de contrat sans séquence : main seule, sans colonne vide. Les réponses et le corrigé se trouvent toujours juste au-dessous.
- Saisie texte française (1T, 2K, 3C, 4P, SA, Passe, X, XX, également symboles et NT). Validation par le bouton ou Entrée ; Entrée sur le corrigé passe à la question suivante. Auto-focus ordinateur uniquement, sans scroll ni apparition forcée du clavier sur téléphone.
- Même normalisation, même légalité et même fonction d'évaluation que les boutons ; propositions guidées et statuts restent des choix. Un texte invalide ou une enchère illégale ne sont pas notés. Le brouillon reprend avec la séance.
- Les données originales (95 séances, 1457 situations dont remédiations), le stockage V49 (même schéma), les statistiques et l'isolement élève/test sont inchangés. Aucun changement de QPJB ni du QPJB2 normal.

## Validation réelle Chromium
1457/1457 situations soumises (1405 via la nouvelle saisie, 52 statuts via boutons) avec validation de l'enchère enregistrée et absence de révélation ; 20 configurations de mise en page à 1366, 768, 375, 320, sans scroll horizontal de document ; essais clavier physique sur séance guidée, saisie invalide, brouillon conservé après rechargement, Entrée depuis le corrigé, mode élève sans cheat. SHA256 des données inchangé : 7165a662415b68dbf900260e867b7d311db14f0b7af911003ae388cb829144d0. Le test `test-v50-browser.cjs` se lance avec `CHROMIUM=/chemin/chromium node test-v50-browser.cjs` dans le dossier. Test des dimensions simulées, pas de test physique smartphone.
