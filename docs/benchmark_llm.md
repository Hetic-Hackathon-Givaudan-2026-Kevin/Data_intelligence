# Comparaison de modèles d'IA : qwen2.5:1.5b contre gemma2:2b

> **À COMPLÉTER.** Seul le passage qwen2.5:1.5b n°1 est renseigné : il reprend l'évaluation du 12/11/2026 (`docs/mesures/qwen_1/evaluation.md`). Les 5 autres passages sont « à mesurer » avec `evaluer.py`.

## Tableau (reporter `evaluation.md` de chaque passage)

| Modèle | Passage | Cas réussis sur 30 | Format respecté (V2) sur 6 | Durée médiane (s) |
|---|---|---|---|---|
| qwen2.5:1.5b | 1 | 29 | 5 | 34 |
| qwen2.5:1.5b | 2 | à mesurer | à mesurer | à mesurer |
| qwen2.5:1.5b | 3 | à mesurer | à mesurer | à mesurer |
| gemma2:2b | 1 | à mesurer | à mesurer | à mesurer |
| gemma2:2b | 2 | à mesurer | à mesurer | à mesurer |
| gemma2:2b | 3 | à mesurer | à mesurer | à mesurer |

Les mêmes valeurs vont dans `mesures/resultats.csv`, puis `python scripts/benchmark_graphe.py` dessine le graphique.

![Durée et cas réussis par modèle](figures/E4_benchmark_modeles.png)

## 3 phrases à rédiger (après les mesures)

1. Le meilleur modèle est : …
2. À quel prix en temps : …
3. Nos limites : données fictives, 30 cas, 3 passages par modèle.
