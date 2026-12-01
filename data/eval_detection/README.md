# Évaluation de la détection des opportunités par spécialité

Mesure la pertinence du moteur de détection (`data/demo_v2/detection.py` et
`regles_detection.json`, ticket DATA-US07) sur **4 spécialités Givaudan** :

| Spécialité | Division | Clients |
|---|---|---|
| Boissons | Taste & Wellbeing | E-01 à E-06 |
| Produits laitiers | Taste & Wellbeing | E-07 à E-12 |
| Plats préparés et sauces | Taste & Wellbeing | E-13 à E-18 |
| Hygiène et soins | Fragrance & Beauty | E-19 à E-24 |

**Données fictives** : aucun vrai client ni vraie marque (un test le vérifie). Les
tendances de marché sont marquées « fictive ». Seul le règlement (UE) 2023/1545 sur les
allergènes de parfum est un fait réel.

## Fichiers

| Fichier | Contenu |
|---|---|
| `generer_jeu.py` | Source du jeu, lisible ; écrit les 4 JSON |
| `clients.json`, `projects.json`, `signals.json` | Entrées du moteur, format de `data/demo_v2` (+ `pour_client` sur les signaux) |
| `attendu.json` | Vérité terrain : opportunités attendues et pièges, par client |
| `evaluer_detection.py` | Lance le moteur client par client et calcule les scores |
| `resultats_detection.md` / `.json` | Résultats (régénérés par le script) |

## Le jeu

Chaque spécialité a 6 clients et le même mélange de cas, écrits avec le vocabulaire du
métier. L'attendu a été écrit comme un commercial le jugerait, **sans partir des mots-clés
des règles**.

| Type de cas | Attendu | Exemple |
|---|---|---|
| `explicite` | opportunité | « nouvelle gamme », « retour technique », « gamme existante » |
| `paraphrase` | opportunité | « lancement d'une ligne de… », « trop chers », « sans benzoate » |
| `vocabulaire_metier` | opportunité | réduire le sucre ou le sel, allergènes, « collection » en parfumerie |
| `double_signal` | 2 opportunités | « nouvelle gamme… avec un budget serré » |
| `marque_distributeur` | opportunité | fabricant laitier sous marque de distributeur |
| `hypothese` | rien | impression du KAM non confirmée |
| `deja_engage` | rien | la demande est déjà un projet actif |
| `negation` | rien | « le budget n'est pas un frein » |
| `marche_seul` | rien | tendance ou règlement sans signal du client |
| `suivi_projet` | rien | « échantillon validé » |

## Lancer

```bash
python data/eval_detection/generer_jeu.py
python data/eval_detection/evaluer_detection.py
python data/eval_detection/generer_controle.py
python data/eval_detection/evaluer_detection.py --controle
python -m pytest -q data/tests/test_eval_detection.py
```

Si une règle change, relancer `evaluer_detection.py` puis commiter les résultats : le test
`test_resultats_a_jour_avec_le_moteur` le rappelle.

## Constats (01/12/2026, synonymes, négation, déjà engagé)

**Méthode, pour ne pas se tromper soi-même.** Les règles ont été corrigées en regardant les erreurs
du jeu principal : son score ne prouve donc plus rien seul. Avant toute modification, un **jeu de
contrôle** de 12 clients (`generer_controle.py`, dossier `controle/`) a été écrit avec d'autres
formulations, puis figé (empreinte SHA-256 relevée). C'est lui qui mesure le vrai progrès.

| Jeu | Avant (30/11) | Après (01/12) |
|---|---|---|
| Principal, 24 clients (sert à régler) | P 72 %, R 50 %, F1 0,59, pièges 11/18 | P 100 %, R 100 %, F1 1,00, pièges 18/18 |
| **Contrôle, 12 clients (jamais réglé dessus)** | P 50 %, R 24 %, F1 0,32, pièges 6/11 | **P 100 %, R 94 %, F1 0,97, pièges 11/11** |

| Changement | Pourquoi |
|---|---|
| Mots entiers (`prix` ne trouve plus `priximité`, `cher` ne trouve plus `chercher`) ; `*` pour un début de mot | Plus de synonymes sans fausses alertes |
| Synonymes métier : ligne, collection, élargir son offre ; reformuler, sans lactose…, retirer, remplacer, réduire + sucre/sel ; signale, remonte, manque ; trop cher, onéreux, marges | `paraphrase` et `vocabulaire_metier` |
| Négation : « pas », « aucun », « jamais », « ni » à 4 mots ou moins, même proposition (« sans » exclu) | `negation` |
| Déjà engagé sans thème : un projet actif qui fait le même travail sur le même produit | `deja_engage` |
| Un signal peut donner un besoin produit **et** une contrainte de budget | `double_signal` |
| R-06 ouverte à tout secteur (fabricant sous marque de distributeur) | `marque_distributeur` |
| R-05 : un mot de prix ou de budget seul ne suffit plus, il faut un mot de pression (serré, hausse, trop, moins…) | 3 fausses alertes sur 14 phrases neutres → 1 |

**Limites, à dire au jury.**

- Les deux jeux et les règles sont écrits par la même personne.
- Une correction (déjà engagé) a été trouvée sur le jeu principal (E-05) mais corrige aussi un cas du contrôle (EC-05) : le contrôle n'est plus totalement « aveugle » pour celle-là.
- Cas encore raté : « une famille de sirops » (EC-01).
- Fausse alerte restante : « le client a augmenté le prix de ses boissons en magasin ».
- Prochaine étape : un 3e jeu écrit par Ossama ou Evrad, sans voir les règles.

## Constats (30/11/2026, après correction du plantage)

Avant correction : précision 68 %, rappel 42 %, F1 0.52. Après : 72 %, 50 %, 0.59.


| Constat | Effet mesuré | Piste |
|---|---|---|
| Mot-clé présent → toujours détecté, bon statut | `explicite` 14/14, statut 18/18 | Garder |
| Paraphrases et mots du métier non reconnus | `paraphrase` 1/9, `vocabulaire_metier` 0/6 | Synonymes par spécialité (ligne, collection, reformuler, sans…, sucre, sel, prix, cher) |
| Négation ignorée | `negation` 0/4 | Écarter « pas de / aucun / n'est pas » avant le mot-clé |
| « Déjà engagé » ne marche que pour les thèmes listés | `deja_engage` 1/4 | Comparer aussi la catégorie au nom des projets actifs |
| Un signal qui touche 2 règles faisait planter le moteur | Corrigé : 0 client planté (avant : 3, et plantage sur les 24 clients d'un coup) ; `double_signal` 3/6 | La 1re règle garde le signal ; la 2e opportunité reste à repérer par le commercial |
| R-06 réservée au secteur « Distribution alimentaire » | `marque_distributeur` 0/1 | Ouvrir R-06 aux fabricants sous marque de distributeur |

Pour juger une version corrigée sans biais, ajouter d'abord de nouveaux clients écrits par
une autre personne : les corrections ne doivent pas être réglées sur ce seul jeu.
