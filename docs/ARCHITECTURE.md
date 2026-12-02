# Architecture Data / IA

État au 01/12/2026. Traits pleins : ce qui fonctionne aujourd'hui. Pointillés : ce qui est prévu (architecture décidée le 30/11), pas encore fait.

![Architecture Data / IA](img/architecture.png)

Source modifiable : [`img/architecture.svg`](img/architecture.svg).

| Groupe | Composant | Où le trouver | État |
|---|---|---|---|
| Interface | Swagger de l'API v2 | `http://localhost:8001/docs` | Fonctionne |
| Interface | Application Next.js (équipe Tech) | Vercel, dépôt `app-hackathon` | Fonctionne ; reçoit les fichiers JSON de la Data |
| Interface | Widget Salesforce | — | Prévu |
| API | API v2 (FastAPI) | `data/api/main.py` | Fonctionne |
| API | API RAG (FastAPI) | dépôt `Gr03-Marvels-MD4` | Fonctionne, avec Ollama |
| API | Back en ligne | Render | Prévu |
| Traitement | Génération du jeu et détection (6 règles) | `data/demo_v2/generer_demo_v2.py`, `detection.py` | Fonctionne, lancée avant les demandes |
| Traitement | Compte rendu (`rules_v1` ou `llm_v2`) | `data/demo_v2/compte_rendu.py` | Fonctionne ; `llm_v2` demande Ollama, sinon retour aux règles |
| Traitement | RAG (6 sections de la fiche, puis 3 questions) | dépôt `Gr03-Marvels-MD4` | Fonctionne, 34 s en moyenne |
| Traitement | Pré-génération et relecture | `data/precalcul/` | Testé contre une fausse API, pas encore lancé avec le modèle |
| Stockage | Fichiers JSON | `data/demo_v2/` | Fonctionne |
| Stockage | ChromaDB (fiches clients) | dépôt `Gr03-Marvels-MD4` | Fonctionne |
| Stockage | PostgreSQL (réponses relues, journal) | `data/precalcul/schema.sql` | Prévu ; schéma testé sur PostgreSQL 16 |
| Services externes | Ollama (`qwen2.5:1.5b`, `qwen2.5:3b`) | sur le PC | Fonctionne en local |

## Cible V3 (spécification du 02/12)

Le schéma ci-dessus montre l'état au 01/12. La V3 fixe une architecture cible : GOR devient une couche d'intelligence commerciale dans Salesforce. Voici, pour chaque couche, ce qui existe déjà et ce qui manque.

| Couche V3 | Rôle | Ce qui existe déjà | Ce qui manque |
|---|---|---|---|
| Sources | Salesforce, Pegasus, Atlas, sources externes autorisées | Données fictives (`data/demo_v2/`, jeu de 10 comptes de la V3) | Accès réels à valider avec Givaudan |
| Préparation Data | Qualité, normalisation, provenance | `data/verifier_jeu.py` ; contrôles V3 dans `data/gor/tracabilite.py` (branche `data/ossama-gor-v3`) | Normalisation et résolution des identités |
| Moteur d'opportunités | Signaux, rapprochement de projets, 5 scénarios, déduplication, deux axes | Détection par 6 règles (`detection.py`) ; déduplication des signaux | Rapprochement entre projets (`PRJ-001` / `PRJ-002`) |
| Moteur de préparation | Brief en 6 blocs, cité et versionné | Compte rendu `rules_v1` / `llm_v2`, RAG à 3 questions, `data/precalcul/` | Format du brief V3 |
| Services GOR | API `/gor/v1/...` | API v2 (`/v2/...`) | Routes V3 |
| Interface | Badge, panneau, fiche et brief dans Salesforce | Application Next.js qui simule le CRM (dépôt `app-hackathon`) | Intégration réelle dans Salesforce |
