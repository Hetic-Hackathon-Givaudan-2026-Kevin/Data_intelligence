# Tests de l'assistant IA du commercial (mission 2)

- `docs/agent/FICHE_COMPORTEMENT_ATTENDU.md` : rôle, entrées, outils, sources, limites et règles R1 à R8, écrits **avant** les tests.
- `cas_de_test.py` : 18 cas (compréhension, ambiguïté, hallucination, manipulation, proactivité), chacun avec son entrée exacte et son résultat attendu.
- `lancer_tests.py` : appelle l'API IA qui tourne et enregistre les vraies réponses dans `docs/agent/resultats/` (traces `.md` et tableau `.csv`).

Lancer (Ollama démarré, depuis la racine du dépôt) :

```bash
cd ia
API_KEY=cle-fictive-g03-test MODEL=qwen2.5:1.5b AI_TIMEOUT=120 uvicorn main:app --port 8000
# dans un autre terminal, à la racine :
python data/agent_tests/lancer_tests.py --serie avant
```

La clé est une clé fictive de test, masquée dans les fichiers de résultats. Données fictives uniquement.
