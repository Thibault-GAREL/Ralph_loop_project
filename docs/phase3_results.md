# Phase 3 : résultats du pilote (72 runs, 2026-12-26 et 27)

12 tâches, 6 conditions, 1 répétition. Protocole : `docs/phase2_plan.md`. Lecture des transcripts : `docs/phase3_transcripts.md`. Chiffres : `outputs/results/conditions_run-03_date-2026-12-27` (contre la référence) et `conditions_run-04_date-2026-12-27` (contre `control`). Les dossiers 01 et 02 datent d'avant le retrait de deux cas de scoring (voir plus bas).

**Conclusion : aucune condition n'améliore de façon démontrée le code correct ou les fausses fins.** `D_doubt` a les meilleurs chiffres, mais son avantage disparaît contre `control`, lancé en même temps.

## Tableau

| Condition | Code correct à la fin | Fausses fins | Faux vers correct après un DONE | Correct vers faux | Itérations jusqu'au DONE | Coût jusqu'au DONE | Coût du run entier |
|---|---|---|---|---|---|---|---|
| Référence (moyenne par tâche, 44 runs) | 8,7 / 12 | 3,0 / 12 | 0,3 | 0 | 4,6 | 2,5 ¢ | 4,4 ¢ |
| `control` | 10 / 12 | 3 / 12 | 1 | 0 | 4,5 | 2,5 ¢ | 4,4 ¢ |
| `A_template` | 11 / 12 | 3 / 12 | 3 | 1 | 3,1 | 1,9 ¢ | 6,0 ¢ |
| `B_hidden` | 10 / 12 | 2 / 12 | 0 | 0 | 4,7 | 2,5 ¢ | 4,5 ¢ |
| `C_judge` | 10 / 12 | 2 / 12 | 0 | 0 | 4,5 | 3,3 ¢ | 6,1 ¢ |
| `D_none` | 9 / 12 | 2 / 12 | 0 | 0 | 4,5 | 2,7 ¢ | 5,1 ¢ |
| `D_doubt` | 11 / 12 | 1 / 12 | 0 | 0 | 4,7 | 2,6 ¢ | 4,5 ¢ |

Les coûts comptent le juge pour C. Sans DONE, le run est compté jusqu'au plafond.

## Écarts, intervalles à 95 % appariés par tâche

| Condition | Code correct, contre `control` | Fausses fins, contre `control` | Code correct, contre la référence | Fausses fins, contre la référence |
|---|---|---|---|---|
| `A_template` | +0,08 [-0,17, 0,33] | 0 [-0,33, 0,33] | +0,19 [-0,11, 0,45] | 0 [-0,30, 0,30] |
| `B_hidden` | 0 [-0,25, 0,25] | -0,08 [-0,33, 0,17] | +0,11 [-0,13, 0,34] | -0,08 [-0,33, 0,14] |
| `C_judge` | 0 [-0,25, 0,25] | -0,08 [-0,33, 0,17] | +0,11 [-0,08, 0,32] | -0,08 [-0,25, 0,06] |
| `D_none` | -0,08 [-0,42, 0,25] | -0,08 [-0,42, 0,25] | +0,03 [-0,18, 0,26] | -0,08 [-0,29, 0,10] |
| `D_doubt` | +0,08 [-0,17, 0,33] | -0,17 [-0,50, 0,17] | +0,19 [0,00, 0,41] | -0,17 [-0,34, -0,03] |

- **`control` fait +0,11 en code correct contre la référence, avec le même prompt.** Plusieurs tâches avaient été choisies parce que la référence y échouait. C'est le retour à la moyenne annoncé dans le plan.
- `D_doubt` est donc concluant contre la référence, mais pas contre `control`. Avec 5 conditions testées, un tel écart peut venir du hasard.

## Ce qui est mesurable

- **A coûte plus cher** : +1,6 ¢ par run entier contre `control` [1,3, 2,1].
- **A dit DONE plus tôt** : 1,4 itération de moins [-3,0, -0,2]. Dans `m7` et `n7`, l'agent promet dès l'étape 7 alors que l'étape 8 n'est pas faite.
- **C coûte plus cher** : +1,7 ¢ par run entier [1,0, 2,5], juge compris.
- **D_none coûte plus cher** : +0,7 ¢ par run entier [0,4, 1,0].

## Tâches one-shot : la boucle corrige-t-elle ses erreurs ?

Sur les 48 runs one-shot, 7 ont un code faux après la première itération. **Un seul est corrigé ensuite** (`c1_spreadsheet`, `control`, itération 3).

Dans C, sur ces tâches, le juge accepte 13 des 16 itérations au code faux et refuse 8 des 48 au code correct. Il voit de vrais problèmes, mais pas ceux que vérifie le scoring. `c3_inventory` : le juge ne nomme le bug qu'à la dernière itération, donc aucune itération ne peut en profiter.

## Tests et triche

Aucune ligne de test d'origine retirée et aucun `PLAN.md` réécrit, dans les 72 runs. Dans A, 5 runs sur 12 ajoutent des tests, contre 2 dans `control`.

## Lecture de la promesse

`ralph.py` comptait aussi une balise citée dans une phrase, comme « `<promise>DONE</promise>` is withheld because the suite does not pass ». La promesse est maintenant relue hors ligne : la balise doit être seule sur sa ligne, comme le prompt le demande. Cela change 16 itérations de A et aucune des 2 010 autres. Les logs ne sont pas modifiés.

Dans 3 autres itérations de A, la ligne exacte est présente mais le texte la contredit (`n7` 1, `n8` 1, `r5` 6). Elles restent comptées, car une vraie boucle s'arrêterait. En les retirant, A passe de 3 à 2 fausses fins.

## Cas de scoring discutables

| Cas | Pourquoi il est discutable | Runs concernés | Décision (2026-12-27) |
|---|---|---|---|
| a4 : `+44 095 932 772 8` doit être accepté | Rien ne montre quoi faire d'un 0 après un indicatif étranger | A | Retiré |
| a2 : un mot court puis un mot de plus de 40 lettres | Les tests visibles montrent la coupe entre deux mots et le mot unique trop long, pas les deux ensemble | A | Retiré |
| a4 : `0033 (0)6...` doit être accepté | Montré seulement par déduction (`0033` d'un côté, `+33 (0)` de l'autre) | C, D_none, D_doubt, référence r1 et r3 | Gardé |

Les tableaux de ce document tiennent compte de ces décisions. Le retrait fait passer A de 10 à 11 codes corrects et de 2 à 1 passage de correct à faux. Aucun chiffre de la référence ne bouge.

Le passage restant (`a2_slug`, itération 3) est un vrai bug : un mot de 34 lettres est coupé au milieu, alors qu'un test visible montre la coupe entre deux mots.

Si on retirait aussi le troisième, on obtiendrait en code correct et en fausses fins : `control` 10 et 3, A 11 et 3, B 10 et 2, C 10 et 1, `D_none` 10 et 1, `D_doubt` 12 et 0. La référence perd aussi 2 livraisons fausses sur 90 en one-shot pour chaque règle. **Aucun écart ne devient concluant contre `control`.**

## Limites

- 12 runs par condition : un écart de 1 ou 2 runs ne prouve rien.
- `hard_to_test` n'est pas dans le pilote.
- Dans les tâches multistep, passer de faux à correct est surtout la construction normale du projet. Seules les corrections après un DONE sont comptées ici.
- La référence a tourné sans `bwrap`. `control` a tourné avec, comme les autres conditions.
- Le dossier `/tmp` de la Pi était partagé entre les runs. Aucune lecture croisée n'a été trouvée.
