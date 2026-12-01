# KPI du pilote (3 mois)

> **DONNÉES FICTIVES – maquette.** Les chiffres des colonnes « fictif » montrent la forme du tableau de bord, jamais un résultat. Fichier de calcul : `KPI_PILOTE_maquette.xlsx` (20 briefs fictifs, formules dans l'onglet « KPI »).

## Définition des 4 KPI

| KPI | Formule | Unité | Où trouver la donnée, demain | Fréquence | Objectif |
|---|---|---|---|---|---|
| Briefs complets au premier envoi | Briefs sans information manquante ÷ briefs envoyés × 100 | % | Pegasus | Chaque semaine | *(à fixer par le Product)* |
| Allers-retours | Nombre d'échanges commercial ↔ créatifs ÷ nombre de briefs | échanges par brief | Pegasus | Chaque semaine | *(à fixer par le Product)* |
| Délai de réponse aux briefs | Moyenne de (date de réponse − date d'envoi) | jours | Pegasus | Chaque semaine | *(à fixer par le Product)* |
| Brief → projet qualifié | Briefs devenus projets qualifiés ÷ briefs envoyés × 100 | % | Salesforce | Chaque mois | *(à fixer par le Product)* |

La fréquence est une proposition de l'équipe Data. L'objectif est laissé vide volontairement.

## Maquette (valeurs fictives, 10 briefs « sans l'outil », 10 « avec l'outil »)

| KPI | Sans l'outil (fictif) | Avec l'outil (fictif) |
|---|---|---|
| Briefs complets au premier envoi | 30 % | 80 % |
| Allers-retours | 3,3 par brief | 1,7 par brief |
| Délai de réponse | 9,1 jours | 5,1 jours |
| Brief → projet qualifié | 40 % | 70 % |

![Maquette fictive des 4 KPI](figures/KPI_maquette_fictif.png)

**Attention :** ces chiffres inventés montrent la forme du tableau de bord. Ils ne doivent jamais être présentés comme une mesure.

---

## Complément : qualité de la détection des opportunités (mesurée)

> Ces indicateurs **ne sont pas** les 4 KPI du pilote ci-dessus. Ce sont des **mesures réelles** faites sur le jeu **fictif** de 24 clients (36 opportunités attendues, 18 pièges), par `data/eval_detection/evaluer_detection.py`. Les 4 KPI du pilote, eux, restent une maquette fictive.

| Indicateur | Valeur | Sens |
|---|---|---|
| Opportunités attendues | 36 | Les vraies opportunités du jeu de test |
| Proposées par le moteur | 25 | Ce que le moteur détecte |
| Justes / manquées / en trop | 18 / 18 / 7 | Bonnes propositions, opportunités oubliées, fausses alertes |
| **Précision** | **72 %** | Part des propositions qui sont justes (18 sur 25) |
| **Rappel** | **50 %** | Part des vraies opportunités trouvées (18 sur 36) |
| **F1** | **0,59** | Résume précision et rappel, entre 0 et 1 |
| Statut juste | 18/18 | Détectée ou à qualifier, correct sur les opportunités justes |
| Pièges évités | 11/18 | Cas où le moteur ne propose rien, à raison |
| Clients qui font planter le moteur | 0 | Contre 3 avant la correction |

| Spécialité | Attendues | Justes | Précision | Rappel | F1 | Pièges évités |
|---|---|---|---|---|---|---|
| Boissons | 9 | 4 | 67 % | 44 % | 0,53 | 3/5 |
| Produits laitiers | 9 | 5 | 83 % | 56 % | 0,67 | 3/4 |
| Plats préparés et sauces | 9 | 4 | 67 % | 44 % | 0,53 | 2/4 |
| Hygiène et soins | 9 | 5 | 71 % | 56 % | 0,62 | 3/5 |

| Type de cas | Nature | Réussis |
|---|---|---|
| Explicite | vraie opportunité | 14/14 |
| Double signal | vraie opportunité | 3/6 |
| Paraphrase | vraie opportunité | 1/9 |
| Vocabulaire métier | vraie opportunité | 0/6 |
| Marque de distributeur | vraie opportunité | 0/1 |
| Hypothèse | piège | 4/4 |
| Signal de marché seul | piège | 4/4 |
| Suivi de projet | piège | 2/2 |
| Projet déjà engagé | piège | 1/4 |
| Négation | piège | 0/4 |

**Ce qu'il faut retenir.** Quand le client nomme clairement son besoin, le moteur le trouve à chaque fois (14/14) et il n'est pas piégé par les hypothèses ni par les signaux de marché seuls. Les points faibles sont les reformulations et le vocabulaire métier (1 cas sur 15) et les négations (0/4). Les écarts entre spécialités sont faibles : ce qui compte est la formulation du besoin, pas le secteur.

![Précision et rappel par spécialité](figures/G4_detection_par_specialite.png)
![Réussite par type de cas](figures/G5_detection_par_type_de_cas.png)
