# GOR V3 — démo Data

Cette brique traduit les décisions des documents `GOR V3.pdf` et `DATA V3.pdf` en un démonstrateur local déterministe. Elle n'est pas une connexion à Salesforce, Pegasus, Atlas ni un modèle d'IA générative.

## Contenu livré

- `reference_dataset.json` : jeu fictif de référence (10 comptes, 10 contacts, 6 projets, 3 signaux) repris de DATA V3.
- `liste_clients.csv` : les 7 comptes `CUSTOMER` du jeu de référence, avec les situations commerciales, responsables, rôles GOR et projets associés.
- `fiches_prospects.md` : fiches des trois prospects `ACC-003`, `ACC-005` et `ACC-010`, sans leur attribuer de besoin non confirmé.
- `engine.py` : contrôles de statut projet, activité, fraîcheur, déduplication, rapprochement explicable, pistes et brief avec références.
- `data_mapping.csv` : champs réels et accès marqués à confirmer, sans supposer la structure des systèmes Givaudan.
- `data_dictionary.json` : dictionnaire de données de démonstration et mapping des preuves des cas P0.1/P0.2, avec les champs encore à confirmer.
- Routes de démonstration dans `data/api/main.py` :
  - `GET /v3/gor/recommendations`
  - `GET /v3/gor/recommendations/{opportunity_id}`
  - `GET /v3/gor/recommendations/{opportunity_id}/brief?account_id=ACC-002`
- Tests ciblés dans `data/tests/test_gor_v3.py`.

## Exécution locale

Depuis la racine du dépôt :

```powershell
python -m pytest data/tests/test_gor_v3.py -q
uvicorn --app-dir data/api main:app --port 8001
```

Le moteur produit deux vues commerciales P0 distinctes à partir de la relation PRJ-001 → PRJ-002 : réutilisation d'une réussite et piste de déblocage. Les niveaux de rapprochement sont fondés sur des dimensions non pondérées; le score numérique reste `null`. Le seuil de trois dimensions centrales pour l'étiquette `STRONG` est une règle de démonstration à valider avec les experts métier.

La démo inclut aussi un candidat prospect en nutrition animale et une piste de réactivation. Les URLs `example.invalid` sont volontairement fictives : ces signaux ne sont pas notifiables.

## Limites / prérequis réels

- Le mapping source est inconnu : chaque champ doit être confirmé par les propriétaires Salesforce, Pegasus, Atlas et Documents.
- `access_scope` et `is_authorized_for_user` du JSON sont uniquement des valeurs de test; l'API V3 ne retourne pas de contacts. En production, filtrer comptes, projets, preuves et contacts avec l'identité authentifiée et les droits des systèmes sources, côté serveur.
- Le seuil d'ancienneté `AGING` (30 jours avant l'expiration) est un choix de démo; les fenêtres max proviennent de DATA V3 et doivent être validées.
- Le matching est une heuristique lexicale déterministe. Les synonymes, différences métier, seuils et scénarios nécessitent une vérité terrain annotée indépendamment.
- Le brief est produit par règles, pas par LLM. Aucun connecteur, registre de décision utilisateur, stockage de versions, notification, monitoring ou intégration Salesforce n'est inclus.
- Le jeu est fictif; les documents de preuve sont des identifiants fictifs. Il ne valide ni une solution technique ni des droits réels.
- Le PDF mentionne également 20 comptes existants à conserver seulement s'ils sont autorisés et exploitables. Ils ne sont pas présents dans ces fiches; les livrables couvrent uniquement les 10 comptes fictifs de référence.
- Les URL des signaux du jeu utilisent `example.invalid` et ne sont pas vérifiables. Les signaux associés aux prospects sont documentés comme exemples uniquement, pas comme faits publics validés.
- `outcome_confirmed_at` est absent du mapping de source fourni et sa valeur dans le jeu de démo est dérivée de `project_end_date`; cette valeur est fictive, pas une preuve réelle de confirmation.
