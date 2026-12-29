# V87 — retour et rejeu instantanés dans le parcours

## Problème et solution

Même après l'ouverture instantanée du parcours en V84, annuler une carte et rejouer exactement le même chemin déclenchait une nouvelle requête au Worker. Le moteur réutilisait parfois ses propres états internes, mais le délai et l'affichage temporaire de calcul subsistaient.

V87 ne modifie que l'interface : un cache mémoire LRU de 64 états par ouverture du parcours. Clé = historique public ordonné exact. La combinaison concrète, le seuil, le mode de sécurité et les places vacantes sont immuables pour cette instance. Fermeture, autre objectif ou nouvelle combinaison détruisent le cache d'états (la reprise du dernier pli déjà existante reste inchangée).

- Stocker seulement la réponse exacte, avec le même historique, tous les départs du déclarant évalués et couleurs déterminées ; chez le défenseur, conserver la valeur conditionnelle exacte lorsqu'un objectif est choisi.
- Ne pas retenir une preuve manquante, un résultat partiel, une fraction invalide, une réponse périmée ou une erreur. La réévaluation reste disponible.
- Réutiliser la réponse sans appel au moteur ni apparition d'un état de calcul ; même rendu, mêmes cartes, historique, probabilités et couleurs.
- Les certificats de sécurité non déterminés et les choix neutres restent recalculables ; pas de stockage persistant ni de calcul spéculatif supplémentaire.

## Recette

- Test autonome Node : `node audit_v87_guide_cache.cjs`. Rejette les fractions invalides, historique incohérent, état partiel, mode inconnu, sécurité non prouvée ; couvre moyenne, état terminal, indépendance des instances, plafond LRU.
- Chromium/WASM réel : 6 combinaisons × 3 viewports (1366/375/320), 90 coups initiaux, annulation et rejeu, réouverture et remise à zéro, x/X, chicane et orientations. 177/180 retours/rejeux sans requête (y compris les racines déjà optimisées), les trois réponses encore non certifiées restent recalculables ; mêmes réponses complètes pour les états réutilisés.
- Parcours conjoint de sécurité (D9/V87532 objectif 4), places vacantes (3 Ouest, 5 Est), moyenne : chacun 8 coups, 16 retours/rejeux sans requête ; les 24 annulations sont synchrones et sous 25 ms sur le poste de recette.
- Comparaison directe V86/V87, Chromium, 3 combinaisons, 48 retours/rejeux : requêtes Worker 45 → 1, mises à jour synchrones 3 → 47 ; médiane clic→confirmation 11,20 → 3,60 ms, p90 18,20 → 5,10 ms. Un résultat incomplet est volontairement recalculé (maximum 90 ms sur cette passe). Historiques et cartes légales identiques ; fractions exactes communes identiques. Mesure locale, pas une promesse de vitesse universelle.
- Migration du vrai service worker V86→V87, ancien résultat IndexedDB inchangé et ancien conseil V86 préservé ; cache d'une autre application intact.
- Moteur Python/WASM et transport inchangés. Aucun changement de probabilité ni de règle. Sauvegardes historiques non modifiées.

Les nouveaux états non visités et les résultats partiels continuent à appeler le moteur exact. Aucun benchmark sur iPhone physique revendiqué.
