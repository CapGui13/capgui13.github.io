# V73 — finition pédagogique (29 décembre 2026)

Base V72 : 4545ea7be8735c4b602ba68b45084b75eade45d9.

## Garanties conditionnelles plus explicites

Quand une seule conjonction de petites cartes ne suffit pas, rechercher deux conditions positives courtes (une ou deux cartes dans chacune), dont l'une ou l'autre suffit. Chaque condition exclut toutes les réalisations sous 100 % ; leur union couvre toutes les réalisations à 100 %. Ne rien extrapoler si la couverture est partielle. Conserver en priorité le texte de la conjonction simple déjà certifiée ; ne modifier ni la plage, ni le badge MS, ni les mains saisies. Cas visibles et masqués suivent exactement la même règle.

Exemples :
- X9x / 8xxxx : 1 levée, 100 % avec (le 7 en main haute et le 6 en main basse) ou le 7 en main basse ; sinon 96,09 %.
- VX98xx / - : 2 levées, garantie conditionnée par (le 5 et le 6) ou le 7. Le résultat sinon provient du même ensemble exhaustif.
- Quand le 7 suffit d'un côté ou de l'autre, dire « le 7 dans l'une des deux mains ».
- Avec des petites cartes précisées, les conditions devenues impossibles sont éliminées en filtrant les réalisations avant la recherche.

Sur 2 140 couples famille/objectif génériques à garantie conditionnelle entièrement couverte, 1 105 disposaient d'une conjonction simple et **449 supplémentaires** admettent maintenant une expression courte exacte. 224 078 cas (réalisations partielles et deux orientations) contrôlés : 159 084 anciennes conditions inchangées ; 50 962 nouvelles formulations, 512 004 comparaisons entre le sens du texte et les résultats effectivement garantis ; 90 couvertures partielles sans nouvelle garantie. L'ancien audit de 448 156 cas sur les deux représentants reste intégralement valide. Les 586 couples génériques restants sans expression courte gardent leur formulation prudente.

## Conseils de jeu

- Reconstruire tous les premiers plis compatibles avec les cartes à partir des deux mains et des réponses certifiées. Refuser toute table incomplète, contradictoire ou carte déjà jouée. Simplifier la liste de décisions uniquement si les actions sont identiques sur chaque observation publique possible ; en cas de preuve absente, revenir à la comparaison abstraite antérieure.
- Au deuxième tour, nommer la main restante si une carte identique en a été jouée au premier pli dans tous les cas. Ne pas modifier le nom d'une carte dans les conditions ni les couvertures ; ne pas assimiler une suite au troisième tour à un deuxième tour. Éviter la répétition de la même amorce dans un sous-cas si elle se trouve déjà dans son en-tête et que le sous-cas conserve une instruction distincte.
- Quand une fourchette simple de deux cartes suit exactement la convention de couvrir une carte supérieure, donner le terme de bridge plutôt que paraphraser l'évidence. Si l'honneur est devenu sec, supprimer le retour trivial seulement lorsque la preuve existante confirme qu'aucune décision supplémentaire n'est ainsi perdue. Exemple R9 / A107543, pour 4 : « Au premier tour, jouer vers la fourchette R-9. » Pas de deuxième tour redondant.
- Quand une fourchette nomme plusieurs cartes supérieures mais le témoin n'utilise que deux réponses, indiquer l'intermédiaire ciblée et l'honneur réellement joué, sans faire supposer une couverture à l'économie différente. Exemple ARX97 / 654, 5 levées : petit vers le 9, prendre avec l'As si D ou V s'intercale. Dans les autres cas, conserver le conseil d'origine.

Vérifications : 143 472 assertions de grammaire et équivalence abstraite ; 98 tables publiques complètes réénumérées indépendamment à partir de toutes les répartitions (98 tables tronquées refusées), 5 632 contrôles d'observations, neuf listes de décision simplifiées et 38 indications de teneur restantes rectifiées. Six occurrences de fourchettes à réponses explicites et deux occurrences de fourchettes simples, respectivement 39 et 12 réponses vérifiées. 30 combinaisons / 54 objectifs : mêmes chiffres et badges, neuf textes plus courts sur la recette principale. Les conseils réellement complexes ne sont pas déclarés simples par raccourci.

## Non-régression

Recette Chromium PC : 17 cas comparés V72/V73 sur la version finale, variantes des conditions, inversion, rangs nommés, R9/AXxxxx (MS conditionnel), R9/A107654 (MS 100 %), R9/A107543 (4 à 98,04 % sans badge), historique et retour/effacement/reprise du pli par pli, archive corrompue et repli Worker. Migration réelle du service worker V72 → V73 : rappel ancien cache en 0,565 s, sans nouveau calcul. Aucun changement dans engine.py, le solveur, les données exactes, le format du cache ou le parcours. Tests physiques iPhone reportés.

Limites : les conditions qui ne possèdent pas de formule courte certifiée demeurent en plage ou en détail. La comparaison d'alternatives strictement inférieures n'est pas réintroduite ; le cas V8 / A976 pour 2 levées (départ du 9 à 43,46 % contre 77,05 % optimal) ne doit plus être affiché. Ne jamais généraliser un libellé ancien d'autre départ sans le témoin de ses réponses.
