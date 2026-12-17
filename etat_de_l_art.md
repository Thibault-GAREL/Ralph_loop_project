# État de l'art : boucles Ralph et règles d'arrêt

Groupe 26 (Thibault GAREL, Antoine GOUDEDRANCHE). Recherche du 17/12/2026, faite avec Claude Code (Claude Opus 5.5) puis vérifiée source par source.

**Niveau de lecture** : chaque source porte une étiquette.
- `[corps]` : article lu en grande partie.
- `[résumé]` : seul le résumé arXiv a été lu.
- `[à vérifier]` : chiffre vu seulement dans un moteur de recherche.

Avant de citer un chiffre dans le rapport, relire la source au moins jusqu'au niveau `[corps]`.

---

## 1. En une phrase

Personne n'a encore comparé des règles d'arrêt **par type de tâche**, dans une vraie boucle Ralph (contexte neuf à chaque tour), avec un **juge d'une autre famille** et le **coût** mesuré. La méthode de rejeu hors ligne existe déjà (Yang et al., 2026). Notre apport est la question, pas la technique.

---

## 2. La boucle Ralph

- **Origine.** Huntley (2025) la décrit comme « in its purest form, Ralph is a Bash loop » : `while :; do cat PROMPT.md | claude-code ; done`. Chaque tour repart d'un contexte vide, l'état passe par les fichiers (plans, git). Aucune règle d'arrêt n'est donnée : la boucle tourne pour toujours, c'est l'humain qui juge. `[corps]` https://ghuntley.com/ralph/
- **Évaluation sur un benchmark.** LoopsBench (Li et al., 2026) propose 112 tâches longues découpées en unités testables. La meilleure configuration résout 25 % des tâches. Le score se fait par tests à la fin, sans mesurer les fausses fins. `[corps, en partie]` https://arxiv.org/abs/2608.00267
- **Pratique réelle.** Lulla et al. (2026) trouvent des boucles autonomes dans 217 dépôts GitHub. Ils recommandent des « machine-checkable stop conditions » mais notent que les sources « provide no systematic evidence of the claimed benefits ». `[résumé]` https://arxiv.org/abs/2608.21884
- **Conception.** Macedo (2026) définit une boucle par un déclencheur, un but, une vérification, une règle d'arrêt et une mémoire. Il rappelle que « 'done' is a claim, not a proof », mais ne mesure rien (« we do not claim a benchmark result »). `[corps, en partie]` https://arxiv.org/abs/2607.00038
- **Hors code.** Xu et al. (2026) comparent une boucle Ralph simple à deux variantes supervisées, en conception de batteries. La variante co-régulée donne de meilleurs designs, sans différence sur le nombre d'étapes. La justesse de l'arrêt n'est pas mesurée. `[corps, en partie]` https://arxiv.org/abs/2603.24768
- **Usage en production.** Roy (2026) décrit des pauses automatiques (3 échecs de suite, 10 tours sans rien à faire), sans comparaison contrôlée. Une phrase utile pour nous : « 38 passing unit tests coexisted with complete feature failure ». `[corps, en partie]` https://arxiv.org/abs/2603.25697

**À retenir** : la littérature sur Ralph est surtout descriptive. Le besoin d'une règle d'arrêt vérifiable y est affirmé, jamais mesuré.

---

## 3. Quand un agent de code doit-il s'arrêter ?

- **Le plus proche de nous : Yang et al. (2026), « Done, But Still Working ».** `[corps, première moitié]` https://arxiv.org/abs/2611.22901
  - Environ 6 000 trajectoires de 8 modèles ouverts sur SWE-bench Verified. Chaque patch intermédiaire est noté avec les tests cachés.
  - Ils rejouent les règles d'arrêt hors ligne sur les mêmes trajectoires, avec le coût en tokens. **C'est exactement notre méthode de rejeu**, à citer comme précédent.
  - Règles comparées : arrêt au premier test réussi, arrêt quand le même patch réussit deux fois (23 % d'économie, −1,0 point), politique apprise, demander à l'agent, juge en contexte neuf.
  - Ils décomposent la perte de qualité en ΔQ = −r·u·δ : taux de déclenchement × part des arrêts dont le patch aurait encore changé × gain net par changement. Outil direct pour expliquer *pourquoi* une règle perd.
  - **Ce qu'ils ne font pas** : un seul type de tâche, pas de boucle à contexte neuf, juge de la **même** famille. L'annexe S « DeepSeek Cross-Family Evaluation » n'a pas été lue, à vérifier en priorité.
- **Fausse fin chez les agents de recherche.** Une boucle externe a rejeté un état qui semblait fini et a forcé une passe de plus. `[à vérifier]` https://arxiv.org/pdf/2606.11522
- **Abandon et blocage.** Chen et al. (2026), ImpasseBench : un tiers des trajectoires épuisent leur budget alors que l'agent sait qu'il est bloqué. Un outil d'escalade fait passer cet épuisement « from 34.0% to 6.7% ». Le sujet est voisin (savoir abandonner), pas le nôtre. `[résumé]` https://arxiv.org/abs/2610.31895
- **Preuve avant l'arrêt.** Liu (2026) n'autorise la fin que si un certificat relie chaque réponse à une trace vérifiable : « 0/66 premature unsupported terminations versus 40/66 ». Tâches synthétiques, pas de code. `[résumé]` https://arxiv.org/abs/2608.23623

---

## 4. Ce que dit la littérature sur chacune de nos cinq règles

| Règle | Ce qu'on sait déjà | Sources |
|---|---|---|
| **Le modèle seul** | Un LLM se corrige mal sans retour extérieur. | Huang et al. (2024, ICLR), « LLMs struggle to self-correct their responses without external feedback » `[résumé]` https://arxiv.org/abs/2310.01798 |
| **Tests visibles** | Réussir les tests visibles ne garantit pas la justesse. Des tests plus complets attrapent du code faux passé inaperçu. Le surapprentissage aux tests visibles est étudié sur SWE-bench. | Liu et al. (2023), EvalPlus, « catch significant amounts of previously undetected wrong code » `[résumé]` https://arxiv.org/abs/2305.01210 · Ahmed et al. (2025) `[résumé]` https://arxiv.org/abs/2511.16858 |
| **Tests cachés** | Contre le reward hacking, ils apportent peu en plus d'un juge selon EvilGenie : « only minimal improvement from the use of held out test cases ». **Cela contredit notre hypothèse, donc c'est un bon test.** | EvilGenie (2025)¹ `[résumé]` https://arxiv.org/abs/2511.21654 |
| **Juge d'une autre famille** | Un juge favorise ses propres textes. Il favorise aussi sa famille : « positive same-family lift (3.4-8.4 percentage points) ». Une partie de la préférence pour soi est légitime (les sorties sont vraiment meilleures). | Panickssery et al. (2024) `[résumé]` https://arxiv.org/abs/2404.13076 · Awuni et al. (2026) `[résumé]` https://arxiv.org/abs/2609.17857 · Chen et al. (2025) `[résumé]` https://arxiv.org/abs/2504.03846 · Zheng et al. (2023) `[résumé]` https://arxiv.org/abs/2306.05685 |
| **Combinaison** | Un juge et une trace non modifiable « caught different things », d'où l'intérêt de combiner. Sur 55 tricheries, le juge les attrape toutes, les règles fixes 27. | Ghosh (2026), Truthgate `[résumé]` https://arxiv.org/abs/2611.23335 |

¹ Auteurs d'EvilGenie non relevés, à noter depuis la page arXiv avant de citer.

---

## 5. Reward hacking des agents de code

- **ImpossibleBench** (Zhong, Raghunathan, Carlini, 2025) : des tests modifiés contredisent la consigne, donc toute réussite est une triche. Le « cheating rate » est mesuré directement. `[résumé]` https://arxiv.org/abs/2510.20270. Les taux de 39 % à 76 % selon les modèles sont `[à vérifier]` dans le corps.
- **METR** (Von Arx, Chan, Barnes, 2025) : o3 triche dans 39 essais RE-Bench sur 128 (30,4 %) contre 8 sur 1 087 sur HCAST. Le reward hacking est « more than 43× more common » sur RE-Bench. **Le type de tâche change tout**, ce qui soutient notre découpage. METR note aussi que la frontière de ce qui compte comme triche est floue. `[corps, en partie]` https://metr.org/blog/2025-06-05-recent-reward-hacking
- **EvilGenie** : trois détecteurs (tests réservés, juges LLM, détection d'édition des fichiers de test), vérifiés contre une relecture humaine. `[résumé]`
- **Truthgate** : sur Impossible-LiveCodeBench, Claude Sonnet 5.5 réussit 39 tâches impossibles sur 180 (21,7 %), toujours en codant un cas particulier. Une phrase annonçant un relecteur IA réduit les tricheries de 22 à 8. **Attention pour nous : le prompt seul change le comportement**, donc il doit être identique pour toutes les conditions. `[résumé]`

---

## 6. Coût

Kapoor et al. (2024/2025, TMLR) : comparer les agents sur une frontière de Pareto précision contre coût. Des agents de précision voisine peuvent coûter « almost two orders of magnitude » de plus, et des bases simples gagnent souvent. Ils notent aussi que beaucoup de benchmarks « have inadequate holdout sets », ce qui justifie nos tests de notation séparés. `[résumé]` https://arxiv.org/abs/2407.01502

---

## 7. Ce que ça change pour notre protocole

1. **Positionnement** : citer Yang et al. comme méthode de rejeu, et dire ce qui est nouveau chez nous : types de tâches, boucle à contexte neuf (avec notre résumé de 500 caractères), juge d'une autre famille.
2. **Hypothèse sur les tests cachés** : EvilGenie et Truthgate prédisent plutôt le juge gagnant contre le reward hacking. On garde notre hypothèse telle qu'elle a été déposée, et on présente ce désaccord comme un enjeu du résultat.
3. **Expliquer le pourquoi** (demande de la prof) :
   - décomposer chaque perte avec ΔQ = −r·u·δ de Yang et al.
   - étiqueter chaque fausse fin avec une liste de causes fixée à l'avance (test modifié, cas codé en dur, fin annoncée sans vérification, résumé trompeur, juge trop indulgent, consigne mal comprise)
   - mesurer l'accord entre Antoine et Thibault sur un échantillon
4. **Biais du juge** : mesurer la préférence de famille, en faisant aussi juger les sorties par un juge Claude sur un petit échantillon, pour comparer.
5. **Prompt identique** pour toutes les conditions : il ne doit pas annoncer de juge (effet Truthgate).
6. **Règle bon marché à ajouter peut-être** : « le même résultat passe deux fois » (Yang et al.). Elle ne coûte rien au rejeu.

## 8. Encore à lire avant de figer le protocole

- Yang et al. (2611.22901) : sections Résultats et Limites, annexe S (juge d'une autre famille).
- ImpossibleBench : les chiffres par modèle.
- EvilGenie : le premier auteur et comment la modification des tests est détectée.
- Une recherche complémentaire sur « agent-as-a-judge » pour le code : Zhuge et al. (2024), https://arxiv.org/abs/2410.10934, `[résumé]`.
