# Évaluation de la détection des opportunités, par spécialité

Jeu fictif : 24 clients, 4 spécialités Givaudan (3 Taste & Wellbeing, 1 Fragrance & Beauty), 36 opportunités attendues et 18 pièges. Moteur : data/demo_v2/detection.py + regles_detection.json (version de main).
Généré par `data/eval_detection/evaluer_detection.py`.

## Résultat par spécialité

| Spécialité | Attendues | Détectées | Justes | Précision | Rappel | F1 | Pièges respectés | Clients plantés |
|---|---|---|---|---|---|---|---|---|
| Boissons | 9 | 5 | 3 | 60 % | 33 % | 0.43 | 3/5 | 1 |
| Produits laitiers | 9 | 6 | 5 | 83 % | 56 % | 0.67 | 3/4 | 0 |
| Plats préparés et sauces | 9 | 5 | 3 | 60 % | 33 % | 0.43 | 2/4 | 1 |
| Hygiène et soins | 9 | 6 | 4 | 67 % | 44 % | 0.53 | 3/5 | 1 |
| **Total** | 36 | 22 | 15 | 68 % | 42 % | 0.52 | 11/18 | 3 |

Statut juste (detected / to_qualify) sur les opportunités justes : 15/15.

## Résultat par type de cas

| Type de cas | Nature | Réussis |
|---|---|---|
| deja_engage | piege | 1/4 |
| hypothese | piege | 4/4 |
| marche_seul | piege | 4/4 |
| negation | piege | 0/4 |
| suivi_projet | piege | 2/2 |
| double_signal | positif | 0/6 |
| explicite | positif | 14/14 |
| marque_distributeur | positif | 0/1 |
| paraphrase | positif | 1/9 |
| vocabulaire_metier | positif | 0/6 |

## Lancement sur les 24 clients d'un coup

Plantage : oui. Erreur : « SE-0601 déclenche deux opportunités (O-06, O-07) : un signal n'est rattaché qu'à une opportunité. »

## Erreurs, client par client

| Client | Spécialité | Erreur | Catégorie | Type de cas |
|---|---|---|---|---|
| E-02 Aquilon Drinks | Boissons | manquee | Nouvelle gamme | paraphrase |
| E-02 Aquilon Drinks | Boissons | manquee | Nouvelle formulation | paraphrase |
| E-02 Aquilon Drinks | Boissons | manquee | Optimisation | paraphrase |
| E-03 Ondine Soft | Boissons | en_trop | Nouvelle formulation | deja_engage |
| E-04 Kilda Water | Boissons | en_trop | Optimisation | negation |
| E-05 Sirocco Juices | Boissons | manquee | Nouvelle formulation | vocabulaire_metier |
| E-06 Polaris Brew | Boissons | plantage | – | SE-0601 déclenche deux opportunités (O-01, O-02) : un signal n'est rattaché qu'à… |
| E-08 Fromagerie Albaret | Produits laitiers | manquee | Nouvelle gamme | paraphrase |
| E-08 Fromagerie Albaret | Produits laitiers | manquee | Nouvelle formulation | paraphrase |
| E-10 Skyrdal Mejeri | Produits laitiers | en_trop | Optimisation | negation |
| E-11 Latteria Brenta | Produits laitiers | manquee | Nouvelle formulation | vocabulaire_metier |
| E-12 Mleczarnia Wisła | Produits laitiers | manquee | Nouvelle référence | marque_distributeur |
| E-14 Cocina Alta | Plats préparés et sauces | manquee | Nouvelle gamme | paraphrase |
| E-14 Cocina Alta | Plats préparés et sauces | manquee | Nouvelle formulation | paraphrase |
| E-14 Cocina Alta | Plats préparés et sauces | manquee | Optimisation | paraphrase |
| E-15 Saveurs du Rhin | Plats préparés et sauces | en_trop | Nouvelle formulation | deja_engage |
| E-16 Atlas Épices | Plats préparés et sauces | en_trop | Optimisation | negation |
| E-17 Bangkok Kitchen Co. | Plats préparés et sauces | manquee | Nouvelle formulation | vocabulaire_metier |
| E-18 Nordhav Seafood | Plats préparés et sauces | plantage | – | SE-1801 déclenche deux opportunités (O-01, O-02) : un signal n'est rattaché qu'à… |
| E-19 Lysa Cosmétiques | Hygiène et soins | manquee | Nouvelle gamme | vocabulaire_metier |
| E-20 Brumea Care | Hygiène et soins | manquee | Nouvelle formulation | vocabulaire_metier |
| E-21 Verdalis Beauty | Hygiène et soins | en_trop | Nouvelle formulation | deja_engage |
| E-22 Sakuya Beauty | Hygiène et soins | en_trop | Optimisation | negation |
| E-23 Andina Cuidado | Hygiène et soins | manquee | Nouvelle formulation | vocabulaire_metier |
| E-24 Nordlys Skin | Hygiène et soins | plantage | – | SE-2401 déclenche deux opportunités (O-01, O-02) : un signal n'est rattaché qu'à… |
