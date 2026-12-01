# Tableau de bord : API RAG « nom du client → 3 questions » (G03)

Données fictives. Les chiffres viennent de `docs/evaluation.md`.

## G1. Réussite par famille de tests
![29 cas réussis sur 30](figures/G1_reussite_par_famille.png)

29 cas sur 30 réussis : la recherche et la reconnaissance du nom sont à 12 sur 12, la génération à 5 sur 6.

## G2. Avant et après le schéma imposé
![Avant et après le schéma imposé](figures/G2_avant_apres_schema.png)

Sans schéma imposé, le format est respecté 0 fois sur 6 ; avec, 5 fois sur 6.

## E4. Comparaison des modèles
<!-- À ajouter après les mesures de l'étape E4 (retirer ces balises) :
![Durée et cas réussis par modèle](figures/E4_benchmark_modeles.png)
Une phrase : quel modèle est le meilleur, à quel prix en temps. -->
*Mesures en cours : voir `benchmark_llm.md`.*

## Qualité de la détection des opportunités
![Précision et rappel par spécialité](figures/G4_detection_par_specialite.png)

Précision 72 %, rappel 50 %, F1 0,59 : 18 opportunités justes sur 25 proposées, sur 36 attendues. Les écarts entre spécialités sont faibles.

![Réussite par type de cas](figures/G5_detection_par_type_de_cas.png)

Le moteur trouve les besoins explicites (14/14) mais presque pas les reformulations (1/9) ni le vocabulaire métier (0/6), et il se laisse piéger par les négations (0/4). Mesure sur un jeu fictif de 24 clients.

## E3. KPI du pilote (maquette fictive)
![Maquette fictive des 4 KPI](figures/KPI_maquette_fictif.png)

**FICTIF** : ces valeurs montrent la forme du tableau de bord pilote, pas un résultat. Définitions et formules dans `KPI_PILOTE.md`.

## Complément : temps de réponse par client
![Temps de réponse par client](figures/G3_temps_par_client.png)

Environ 30 à 50 secondes par client (médiane 34 s) : on prépare la veille, pas en direct.

## Limites
- Données fictives, aucune connexion aux systèmes réels.
- Petit nombre de cas (30 pour l'API ; 36 opportunités attendues pour la détection) et une seule mesure pour le modèle de référence à ce jour.
- Pas encore de relecture des questions par un commercial.
