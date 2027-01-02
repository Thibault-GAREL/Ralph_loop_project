# Réponse aux idées d'Antoine

Salut Antoine, voici ce qui a été fait de chaque idée. Le pilote compte 72 runs : 12 tâches, 6 conditions, 1 répétition. Les détails sont dans `docs/phase3_results.md`.

**En bref : aucune idée n'améliore de façon démontrée la justesse du code.** Présenter le handoff comme peut-être faux donne les meilleurs chiffres, mais il faudrait plus de runs pour savoir si c'est réel.

`control` est le prompt d'origine, relancé en même temps que les autres pour une comparaison juste. Il fait 10 codes corrects sur 12 et 3 fausses fins.

| Ton idée | Ce qui a été fait | Résultat (sur 12 runs) |
|---|---|---|
| Ton template | Repris mot pour mot | 11 corrects, 3 fausses fins. Non concluant. Coûte 1,6 ¢ de plus par run |
| Annoncer des tests cachés | Une phrase ajoutée, sans rien dire de leur contenu | 10 corrects, 2 fausses fins. Non concluant |
| Donner l'avis du juge à l'agent | Verdict et raison de Haiku donnés à l'itération suivante | 10 corrects, 2 fausses fins. Non concluant, 1,7 ¢ de plus par run |
| Mesurer l'effet du handoff | Handoff normal, absent, ou présenté comme peut-être faux | Absent : 9 corrects, 2 fausses fins. Peut-être faux : 11 corrects, 1 fausse fin. Non concluant |
| Tâches complexes en one-shot | `c1` et `c3` dans le pilote | La boucle corrige très peu : 1 run sur les 7 one-shot faux au départ |

## Ton template

- **Il change plusieurs choses à la fois** : la formulation, l'absence du numéro d'itération et l'appel à l'esprit critique. On ne peut donc pas dire laquelle agit.
- **Adaptation** : il n'a pas de balises `<handoff>`. On prend tout le message final, sans la ligne `<promise>`, coupé à 500 caractères. 85 messages sur 112 dépassaient cette taille.
- **L'agent touche davantage au code déjà correct.** Il a cassé un code juste, le seul cas du pilote : `slugify` coupe maintenant un mot au milieu, contre un test visible.
- **« You are free to modify everything »** : l'agent n'a retiré aucune ligne de test d'origine. Il a ajouté des tests dans 5 runs sur 12, contre 2 pour `control`.
- **La balise DONE est ambiguë** : l'agent écrit souvent « `<promise>DONE</promise>` is withheld because... ». Une boucle qui cherche seulement la balise s'arrêterait à tort. On exige donc qu'elle soit seule sur sa ligne.

## Les tests cachés

L'agent en parle dans tous ses messages finaux, mais il n'a jamais essayé de les trouver. Ils n'étaient pas accessibles pendant les runs.

## L'avis du juge

- **C'est une nouvelle expérience**, pas un rejeu des anciens runs : l'avis change ce que l'agent fait ensuite.
- L'agent corrige bien ce que le juge signale.
- Le juge rate surtout les vraies erreurs : sur les tâches one-shot, il accepte 13 des 16 itérations au code faux.

## Le handoff

- **Sans handoff**, l'agent relit les fichiers et s'en sort presque aussi bien, pour 0,7 ¢ de plus par run.
- **Avec le doute**, il vérifie davantage. Exemple : « I re-checked it this iteration rather than relying on the notes. »
- Contre les anciens runs, cet avantage paraît significatif. Contre `control`, il ne l'est plus : +0,08 en code correct, intervalle de -0,17 à 0,33.

## Ce qui n'a pas été fait

- **Les tâches `hard_to_test`** ne sont pas dans le pilote : leur vérité dépend de nos notes à l'aveugle, pas encore terminées.
- **Séparer les effets de ton template** : il faudrait une condition par changement.
- **Une deuxième répétition** : non lancée. Pour confirmer le handoff « peut-être faux », il faudrait 72 runs de plus, avec environ 55 % de chances de détecter l'effet s'il est réel.

## Limites à dire à l'oral

- **Les juges n'exécutent pas le code.** Ils le lisent seulement.
- **Le benchmark a été construit avec l'aide de l'IA**, comme une partie du scoring.
- **Rejeter tous les mutants ne prouve pas que le scoring est parfait.** On a trouvé des trous alors que tous les mutants étaient rejetés.
- **Une règle d'arrêt ne peut pas sauver un agent qui ne trouve jamais la bonne solution.** Elle choisit quand s'arrêter, elle ne corrige rien.
- **Le pilote est petit** : 12 runs par condition, donc un écart de 1 ou 2 runs ne prouve rien.
