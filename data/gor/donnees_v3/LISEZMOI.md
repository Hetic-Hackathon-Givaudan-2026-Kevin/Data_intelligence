# Copie du jeu GOR V3 de l'équipe

- Copie, sans modification, des 14 fichiers JSON de `app-hackathon/web/data/gor` (jeu GOR V3 de l'équipe Data, pas encore poussé dans app-hackathon), faite le 02/12/2026.
- Toutes les lignes des 12 fichiers de données portent `is_simulated = true` ; `export_app.json` (correspondance avec l'app) et `tests_p0.json` (cas de test) n'ont pas ce champ.
- Sert aux routes `/gor/v1` et au contrôle `data/gor/controle_data_v3.py` quand app-hackathon n'est pas à côté du dépôt (voir l'ordre de recherche dans `data/api/README.md`).
- À recopier si le jeu change (relancer ensuite `python data/gor/controle_data_v3.py` et `python -m pytest -q`).
