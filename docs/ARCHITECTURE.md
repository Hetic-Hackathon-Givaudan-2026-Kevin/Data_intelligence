# Architecture Data / IA

## Architecture GOR V3 (02/12)

Traits pleins : ce qui existe dans le jeu GOR (branche locale d'app-hackathon). Pointillés : la cible V3, pas encore faite. En bleu : la partie d'Ossama (contrôle DATA V3, routes `/gor/v1`, Swagger). Toutes les données sont simulées.

![Architecture GOR V3](img/architecture_v3.png)

Source modifiable : [`img/architecture_v3.svg`](img/architecture_v3.svg).

> **Le jeu GOR n'est pas encore poussé dans app-hackathon.** Les données et les règles GOR n'existent que dans une branche locale (`local/donnees-gor`) : sur GitHub, aucune branche d'app-hackathon ne contient encore `web/data/gor`.

| Composant | Où le trouver | État |
|---|---|---|
| Données GOR (DATA V3) : 30 comptes, 10 contacts, 46 projets, 3 signaux, 9 preuves, 5 relations, 6 pistes, 6 briefs, 18 tests P0 | `app-hackathon/web/data/gor` ; copie dans ce dépôt : `data/gor/donnees_v3/` | Existe dans le jeu GOR (branche locale d'app-hackathon) |
| Règles : activité des projets, fraîcheur des signaux, rapprochement, pistes, briefs, tests P0 | `app-hackathon/web/scripts/gor` : `build.mjs`, `regles.mjs`, `p0.mjs` (et `briefs.mjs`) | Existe dans le jeu GOR (branche locale d'app-hackathon) |
| Export vers l'app : FreshWave et VitaSpring ajoutés aux fichiers de l'app, 2 pistes P0 | `app-hackathon/web/data/gor/export_app.json` | Existe dans le jeu GOR (branche locale d'app-hackathon) |
| Routes `/gor/v1` : comptes, pistes, preuves, briefs, contacts, décision de démo | `data/api/gor_v1.py` (Data_intelligence), API sur le port 8001 en local | Existe (en local, 20 tests) |
| Contrôle DATA V3, indépendant des règles qui produisent les données | `data/gor/controle_data_v3.py`, rapport `docs/CONTROLE_DATA_V3.md` | Existe (9 règles conformes, 5 écarts sur les URL des signaux) |
| App Next.js : volet GOR et radar | dépôt `app-hackathon` (Vercel) | Existe dans le jeu GOR (branche locale d'app-hackathon) |
| Journal `AuditEvent` (décisions, statut par commercial) | — | Cible (la démo garde les décisions en mémoire) |
| Normalisation des identités entre Salesforce, Pegasus et Atlas | — | Cible |
| API GOR en ligne, avec droits par utilisateur | — | Cible |
| Panneau GOR dans Salesforce : badge, pistes, brief, décision | — | Cible |

### Trajet d'une demande

Exemple réel sur l'API locale (port 8001), routes de `data/api/gor_v1.py`. Sur le schéma, le numéro 1 est la requête (étapes 1 et 2 ci-dessous), le numéro 2 la lecture des fichiers et le filtre sur les comptes du commercial (étapes 3 et 4), et le numéro 3 la réponse JSON qui contient `OPP-001` et `OPP-002` (fin de l'étape 4) :

1. Le commercial `USER-002` (propriétaire de VitaSpring Drinks, `ACC-002`) demande ses pistes, depuis Swagger (`/docs`, section « GOR V3 ») ou depuis l'app.
2. La demande arrive sur `GET /gor/v1/opportunities?user_id=USER-002` (fonction `lister_pistes`).
3. `gor_v1.py` lit les fichiers JSON du jeu GOR V3 au premier appel (`_donnees` : `opportunities.json`, `opportunity_accounts.json`, `accounts.json`…), dans le dossier donné par `GOR_DATA_DIR`, sinon `app-hackathon/web/data/gor`, sinon `data/gor/donnees_v3`.
4. Il ne garde que les pistes dont un compte visé (`opportunity_accounts.json`) a pour `account_owner_id` le commercial qui demande (`_proprietaire_d_un_compte_vise`), et renvoie `OPP-001` et `OPP-002`.
5. `GET /gor/v1/opportunities/OPP-002` (`lire_piste`) renvoie la piste et ses preuves détaillées, dont `DOC-PRJ-001` : `source_system` `PEGASUS`, `source_record_id` `PEG-001`.
6. `GET /gor/v1/preparations/PREP-002?user_id=USER-002` (`lire_brief`) renvoie le brief. Pour un autre commercial (`USER-004`), la réponse est `403` « brief réservé au commercial du compte ».
7. `POST /gor/v1/opportunities/OPP-002/decision` (`decider`) enregistre la décision du commercial (statut, référence d'action) dans une liste **en mémoire** (`DECISIONS`), perdue à l'arrêt de l'API. Cible : un journal `AuditEvent` en base, avec l'identité issue de la connexion Salesforce.

## Prototype v2 (état au 01/12)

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
| Sources | Salesforce, Pegasus, Atlas, sources externes autorisées | Données fictives (`data/demo_v2/`, jeu de 10 comptes de la V3). **Depuis le 02/12 :** données GOR V3 (`app-hackathon/web/data/gor` : 10 comptes DATA V3 et 20 comptes existants) | Accès réels à valider avec Givaudan ; URL des 3 signaux (`docs/CONTROLE_DATA_V3.md`) |
| Préparation Data | Qualité, normalisation, provenance | `data/verifier_jeu.py` ; contrôles V3 dans `data/gor/tracabilite.py` (branche `data/ossama-gor-v3`, fusionnée dans `data/ossama-semaine2`) ; **contrôle DATA V3 des données GOR** (`data/gor/controle_data_v3.py`) ; activité et fraîcheur calculées par `web/scripts/gor/regles.mjs` | Normalisation et résolution des identités |
| Moteur d'opportunités | Signaux, rapprochement de projets, 5 scénarios, déduplication, deux axes | Détection par 6 règles (`detection.py`) ; déduplication des signaux. **Existe maintenant dans app-hackathon :** rapprochement entre projets (`buildRelations`, dont `PRJ-001` / `PRJ-002`) et pistes (`buildOpportunities`, 6 pistes sur 4 scénarios), avec preuves | `NEW_NEED_DETECTION` jamais déclenché faute de données (`LISEZMOI.md`, question 9) ; jeu GOR pas encore poussé (branche locale d'app-hackathon) |
| Moteur de préparation | Brief en 6 blocs, cité et versionné | Compte rendu `rules_v1` / `llm_v2`, RAG à 3 questions, `data/precalcul/`. **Existe maintenant dans app-hackathon :** 6 briefs (`buildBriefs`, `preparations.json`) avec `source_references`, version des règles et 0 à 3 questions | Validation du format par le Product ; jeu GOR pas encore poussé (branche locale d'app-hackathon) |
| Services GOR | API `/gor/v1/...` | API v2 (`/v2/...`). **Existe maintenant en local :** routes `/gor/v1` (`data/api/gor_v1.py`) qui lisent les données GOR V3 | API en ligne, authentification (l'identité viendrait de Salesforce), journal `AuditEvent` |
| Interface | Badge, panneau, fiche et brief dans Salesforce | Application Next.js qui simule le CRM (dépôt `app-hackathon`) ; 2 pistes P0 exportées vers l'app (`export_app.json`) | Intégration réelle dans Salesforce |
