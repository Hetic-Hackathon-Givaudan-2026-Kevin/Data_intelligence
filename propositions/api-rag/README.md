# Corrections proposées pour l'API RAG (dépôt `Gr03-Marvels-MD4` d'Amir)

Proposition d'Ossama, préparée le 28/11/2026, **à discuter en groupe avant d'être appliquée**. Rien n'a été envoyé sur le dépôt d'Amir : tout est dans le fichier `corrections-api-rag.patch`, un commit prêt à appliquer.

## Ce que change le correctif

| Problème (voir `docs/`) | Fichier | Correction |
|---|---|---|
| 1. API sans clé, ouverte à tous les sites, exposée par ngrok (`SECURITE_LLM.md`, limites) | `config.py`, `api.py` | Clé d'accès optionnelle `API_KEY` (en-tête `x-api-key`, comme l'API V1) sur toutes les routes sauf `/health`. Sites autorisés limités par `CORS_ORIGINS` (par défaut l'écran Next.js en local) |
| 2. Nom du responsable commercial envoyé au LLM (`RGPD.md`, minimisation) | `fiches_clients/` | Rôle « KAM A (fictif) »… à la place du nom, repris de `Data_intelligence`. Fiches `.md` régénérées par `generer_fiches_md.py` |
| 4. Le message 404 liste tous les clients (`SECURITE_LLM.md`, test 3) | `clients.py` | Message neutre : « client inconnu (liste des noms : GET /clients) » |
| 8. Le texte tapé est répété dans le message 404 (test 3, cas 3) | `clients.py` | Le texte tapé n'est plus répété |
| 6. Une donnée effacée reste dans ChromaDB (`RGPD.md`, droits des personnes) | `ingest_clients.py` | Après l'ajout, suppression des morceaux absents des fiches |
| Recommandation du test 4 (`SECURITE_LLM.md`) | `clients.py` | Une question qui cite un autre client est écartée, comme le vocabulaire interne |

Le README d'Amir est mis à jour (lancement, configuration).

## Vérification

- 7 tests ajoutés dans `test_clients.py`, un par correction.
- Ils échouent sur le code actuel d'Amir et passent avec le correctif.
- Avec le correctif : **23 tests réussis sur 23** (16 existants + 7 nouveaux), vérifié le 28/11/2026 sur une copie neuve du dépôt.

## Comment l'appliquer, si le groupe est d'accord

Dans le dépôt `Gr03-Marvels-MD4`, avec Git Bash :

```
git checkout -b corrections-securite
git am chemin/vers/corrections-api-rag.patch
python -m pytest -q
```

Le dernier test doit afficher `23 passed`. Ensuite, relancer `python ingest_clients.py` pour recharger les fiches sans noms.

Pour définir la clé avant ngrok :

```
export API_KEY=une-cle-secrete        # Git Bash
$env:API_KEY = "une-cle-secrete"      # PowerShell
```

L'écran de Tech devra alors envoyer l'en-tête `x-api-key` à chaque appel.

## Ce qui n'est pas dans le correctif

- **Lien entre une question et l'extrait qui l'a inspirée** (problème 9) : il faudrait changer la consigne donnée au modèle. C'est un choix à faire avec Amir, car un petit modèle risque de rater plus souvent le format, donc de passer plus souvent en plan B.
- **Valeur par défaut de `API_KEY`** : vide, pour ne pas gêner l'usage local. On peut aussi la rendre obligatoire, comme l'API V1.
