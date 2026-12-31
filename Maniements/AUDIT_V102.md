# Audit V102 — reprise du pli par pli (31 décembre 2026)

## Diagnostic et correction

Base publiée : V101, commit bd092660d532b83bfc298e8aba7ffc7d546b5e90.
La fermeture du panneau mémorisait l'historique et la dernière réponse mais
perdait la table des états exacts déjà visités (V87). Après réouverture,
« Revenir en arrière » pouvait donc recalculer tous les anciens états.
Si l'utilisateur fermait pendant un calcul puis rouvrait immédiatement,
une seconde demande identique était envoyée au Worker principal.

Le correctif garde le LRU avec la reprise existante (20 reprises, 64 états
par parcours et 128 états exacts au total) et mutualise les promesses
uniquement pour la même génération, les mêmes deux mains concrètes, le
même objectif, le même mode de sécurité, les mêmes places vacantes et le
même historique public. Une réponse complète arrivant pendant que le
panneau est fermé peut enrichir le cache de reprise. Les réponses partielles,
erreurs, annulations et réponses d'une ancienne génération ne sont pas
ajoutées. Une erreur n'empêche pas de retenter. Ni stockage persistant
supplémentaire ni modification du transport, du moteur ou des preuves.

## Recette réelle Chromium

| Combinaison, objectif, écran | Demandes retours V101/V102 | Demandes réouverture pendant calcul V101/V102 |
| --- | ---: | ---: |
| R9 / AXxxxx, 4, 1366 px | 4 / 0 | 2 / 1 |
| AV975 / 84, 4, 375 px | 4 / 1 | 2 / 1 |
| ARD1032 / 4, 6, 320 px | 4 / 0 | 2 / 1 |
| D9 / V87532, 4, sécurité, 1280 px | 4 / 0 | 2 / 1 |
| Total | 16 / 1 | 8 / 4 |

Cinq cartes puis fermeture/réouverture, cinq retours, nouveau choix puis
fermeture/réouverture pendant une vraie demande. Le test retarde seulement
la livraison d'une véritable réponse, sans inventer de résultat.
Comparaison des historiques, cartes possibles, choix, statuts et fractions
exactes avant/après. AV975/84 : l'état initial du premier défenseur n'avait
pas encore de fraction certifiée, le recalcul est maintenu et fournit la
valeur 0. Une valeur non encore calculée n'est pas traitée comme égale à 0.
Les fractions définies des deux versions sont identiques ; aucun débordement,
aucune erreur JS. Les temps de clic mesurés sont bruités : seule la diminution
du nombre de demandes est revendiquée.

Trois parcours avancés réels : sécurité, places vacantes [3,5], moyenne.
Huit choix, fermeture/réouverture, huit retours, huit rejeux par mode :
48 reprises exactes sans requête, 24 retours synchrones en moins de 25 ms.
Changement d'objectif et de combinaison, retour aux deux mains initiales,
fermeture pendant calcul puis livraison avant réouverture : aucun mélange
et aucune demande supplémentaire. 15 assertions synthétiques supplémentaires
contrôlent la coalescence, le rejet des valeurs non certifiées, l'invalidation
de génération, les erreurs, les limites et la conservation des historiques.

Les 514 charges réelles du corpus V101 (512 hybrides et 2 natives)
produisent également un HTML des objectifs strictement identique, sans
erreur JS. Le moteur, les archives et le transport ont été comparés octet
pour octet.

Migration réelle du service worker V101 → V102 : deux anciens enregistrements
IndexedDB intacts, cache d'une autre application intact, nouvelle version
activée ; résultats et alertes V101 encore accessibles après fermeture et
réouverture hors ligne. Pas de test physique iPhone.

Scripts : audit_v102_guide.cjs, _special.cjs, _switch.cjs, _invariants.cjs,
_migration.cjs et _render.cjs. Préparer baseline-site et candidate-site
depuis les commits respectifs, avec le dossier Maniements complet et le
corpus render-corpus.jsonl de la recette V101 ; servir localement aux ports
précisés dans les scripts. Les tests de migration copient les fichiers
index et SW du candidat vers une copie de la base. Node/Playwright et
CHROMIUM doivent pointer vers un navigateur réel.
