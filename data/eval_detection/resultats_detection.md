# Évaluation de la détection des opportunités, par spécialité

Jeu fictif : 24 clients, 4 spécialités Givaudan (3 Taste & Wellbeing, 1 Fragrance & Beauty), 36 opportunités attendues et 18 pièges. Moteur : data/demo_v2/detection.py + regles_detection.json.
Généré par `data/eval_detection/evaluer_detection.py`.

## Résultat par spécialité

| Spécialité | Attendues | Détectées | Justes | Précision | Rappel | F1 | Pièges respectés | Clients plantés |
|---|---|---|---|---|---|---|---|---|
| Boissons | 9 | 9 | 9 | 100 % | 100 % | 1.00 | 5/5 | 0 |
| Produits laitiers | 9 | 9 | 9 | 100 % | 100 % | 1.00 | 4/4 | 0 |
| Plats préparés et sauces | 9 | 9 | 9 | 100 % | 100 % | 1.00 | 4/4 | 0 |
| Hygiène et soins | 9 | 9 | 9 | 100 % | 100 % | 1.00 | 5/5 | 0 |
| **Total** | 36 | 36 | 36 | 100 % | 100 % | 1.00 | 18/18 | 0 |

Statut juste (detected / to_qualify) sur les opportunités justes : 36/36.

## Résultat par type de cas

| Type de cas | Nature | Réussis |
|---|---|---|
| deja_engage | piege | 4/4 |
| hypothese | piege | 4/4 |
| marche_seul | piege | 4/4 |
| negation | piege | 4/4 |
| suivi_projet | piege | 2/2 |
| double_signal | positif | 6/6 |
| explicite | positif | 14/14 |
| marque_distributeur | positif | 1/1 |
| paraphrase | positif | 9/9 |
| vocabulaire_metier | positif | 6/6 |

## Lancement sur les 24 clients d'un coup

Plantage : non.

## Erreurs, client par client

| Client | Spécialité | Erreur | Catégorie | Type de cas |
|---|---|---|---|---|
