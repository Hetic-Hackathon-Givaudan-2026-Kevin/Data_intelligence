# Comparaison de modèles d'IA : qwen2.5:1.5b contre gemma2:2b

Les valeurs ci-dessous viennent des six rapports `docs/mesures/*/evaluation.md`, générés le 30/11/2026.

## Tableau (reporter `evaluation.md` de chaque passage)

| Modèle | Passage | Cas réussis sur 30 | Format respecté (V2) sur 6 | Durée médiane (s) |
|---|---|---|---|---|
| qwen2.5:1.5b | 1 | 29 | 5 | 18 |
| qwen2.5:1.5b | 2 | 29 | 5 | 31 |
| qwen2.5:1.5b | 3 | 29 | 5 | 33 |
| gemma2:2b | 1 | 27 | 3 | 66 |
| gemma2:2b | 2 | 29 | 5 | 65 |
| gemma2:2b | 3 | 28 | 4 | 64 |

Les mêmes valeurs vont dans `mesures/resultats.csv`, puis `python scripts/benchmark_graphe.py` dessine le graphique.

![Durée et cas réussis par modèle](figures/E4_benchmark_modeles.png)

## Résumé

1. Sur ces essais, qwen2.5:1.5b obtient 29/30 cas réussis à chaque passage, contre 27, 29 et 28/30 pour gemma2:2b ; le format V2 est respecté 5/6 fois à chaque passage Qwen, contre 3/6, 5/6 et 4/6 pour Gemma.
2. Les médianes de génération par passage sont de 18, 31 et 33 s pour Qwen, contre 66, 65 et 64 s pour Gemma ; la médiane de ces trois valeurs est de 31 s contre 65 s.
3. Ces résultats restent indicatifs : données fictives, 30 cas de test, trois passages par modèle, contrôles automatiques par mots-clés et aucune validation des questions par un commercial.
