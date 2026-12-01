# Évaluation de la détection des opportunités, par spécialité

Jeu fictif : 12 clients, 4 spécialités Givaudan (3 Taste & Wellbeing, 1 Fragrance & Beauty), 17 opportunités attendues et 11 pièges. Moteur : data/demo_v2/detection.py + regles_detection.json.
Généré par `data/eval_detection/evaluer_detection.py`.

## Résultat par spécialité

| Spécialité | Attendues | Détectées | Justes | Précision | Rappel | F1 | Pièges respectés | Clients plantés |
|---|---|---|---|---|---|---|---|---|
| Boissons | 4 | 3 | 3 | 100 % | 75 % | 0.86 | 3/3 | 0 |
| Produits laitiers | 4 | 4 | 4 | 100 % | 100 % | 1.00 | 2/2 | 0 |
| Plats préparés et sauces | 5 | 5 | 5 | 100 % | 100 % | 1.00 | 3/3 | 0 |
| Hygiène et soins | 4 | 4 | 4 | 100 % | 100 % | 1.00 | 3/3 | 0 |
| **Total** | 17 | 16 | 16 | 100 % | 94 % | 0.97 | 11/11 | 0 |

Statut juste (detected / to_qualify) sur les opportunités justes : 16/16.

## Résultat par type de cas

| Type de cas | Nature | Réussis |
|---|---|---|
| deja_engage | piege | 2/2 |
| hypothese | piege | 2/2 |
| marche_seul | piege | 2/2 |
| negation | piege | 4/4 |
| suivi_projet | piege | 1/1 |
| double_signal | positif | 2/2 |
| explicite | positif | 3/3 |
| marque_distributeur | positif | 1/1 |
| paraphrase | positif | 6/7 |
| vocabulaire_metier | positif | 4/4 |

## Lancement sur les 12 clients d'un coup

Plantage : non.

## Erreurs, client par client

| Client | Spécialité | Erreur | Catégorie | Type de cas |
|---|---|---|---|---|
| EC-01 Vallon Sirops | Boissons | manquee | Nouvelle gamme | paraphrase |
