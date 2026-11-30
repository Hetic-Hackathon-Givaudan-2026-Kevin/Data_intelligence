# Comparaison de modèles d'IA : qwen2.5:1.5b contre gemma2:2b

> **À COMPLÉTER avec de vraies mesures.** Aucune valeur n'est inscrite ici : elles viennent de `docs/mesures/*/evaluation.md`, après les 6 passages de `evaluer.py`.

## Tableau (reporter `evaluation.md` de chaque passage)

| Modèle | Passage | Cas réussis sur 30 | Format respecté (V2) sur 6 | Durée médiane (s) |
|---|---|---|---|---|
| qwen2.5:1.5b | 1 | | | |
| qwen2.5:1.5b | 2 | | | |
| qwen2.5:1.5b | 3 | | | |
| gemma2:2b | 1 | | | |
| gemma2:2b | 2 | | | |
| gemma2:2b | 3 | | | |

Les mêmes valeurs vont dans `mesures/resultats.csv`, puis `python scripts/benchmark_graphe.py` dessine le graphique.

![Durée et cas réussis par modèle](figures/E4_benchmark_modeles.png)

## 3 phrases à rédiger (après les mesures)

1. Le meilleur modèle est : …
2. À quel prix en temps : …
3. Nos limites : données fictives, 30 cas, 3 passages par modèle.
