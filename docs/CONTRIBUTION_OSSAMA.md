# Ma contribution – Ossama Farhaoui (équipe Data, G03)

Ce document ne dit que ce que les commits montrent. Source : `git log --all --author="Ossama" --format="%h %ad %s" --date=short`, relevé le 02/12/2026.

Le journal compte 79 identifiants pour 56 messages différents : les commits du 11 au 13/11 existent sur deux branches, avec le même message et deux identifiants. Ci-dessous, chaque commit n'apparaît qu'une fois, avec un identifiant présent sur GitHub : les 17 premiers commits (11/11 et 12/11, jusqu'à DATA-US09) portent l'identifiant de la branche `data/ossama` ; tous les autres, à partir de DATA-US10 (12/11), celui de la branche `data/ossama-semaine2`. La colonne « Ce qu'il fait » résume le commit en mots simples ; le message exact est dans `git log`.

## 1. Mes commits, par thème

### Premiers travaux : questions, moteur V1, signaux de marché (11-12/11)

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `46a3e8f` | 2026-11-11 | Banque de 36 questions (CSV vers JSON) et ses tests | [`data/questions/`](../data/questions/) |
| `48cc916` | 2026-11-11 | Moteur V1 par règles : propose les questions du prochain rendez-vous | [`data/questions/moteur.py`](../data/questions/moteur.py) |
| `42b1a53` | 2026-11-11 | Mots vides « marché » et « gamme » pour la déduction d'opportunité | [`data/questions/moteur.py`](../data/questions/moteur.py) |
| `c0417d2` | 2026-11-11 | Premier jeu de données de démo pour l'app | [`data/demo/`](../data/demo/) |
| `e11323c` | 2026-11-11 | API FastAPI de démo (clients, opportunités, questions du moteur V1) | [`data/api/main.py`](../data/api/main.py) |
| `ea2a724` | 2026-11-12 | Signaux de marché calculés sur Open Food Facts (licence ODbL) | [`data/signaux/`](../data/signaux/) |
| `4450c08` | 2026-11-12 | Signaux de marché sur la période 2020-2022, pour éviter un biais de maturité | [`data/signaux/`](../data/signaux/) |
| `18be9b2` | 2026-11-12 | Revue des sources open data complémentaires (retenues ou écartées) | [`data/sources/`](../data/sources/) |

### Jeu de démo v2 et API v2 (12-13/11)

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `158f33f` | 2026-11-12 | Portefeuille de clients fictifs (DATA-US03) | [`data/demo_v2/`](../data/demo_v2/) |
| `b8ebf0e` | 2026-11-12 | Projets rattachés aux clients (DATA-US04) | [`data/demo_v2/`](../data/demo_v2/) |
| `3729c58` | 2026-11-12 | Opportunités et signaux (DATA-US05 et US06) | [`data/demo_v2/`](../data/demo_v2/) |
| `c214280` | 2026-11-12 | Modèle de données (DATA-US02) | [`data/demo_v2/MODELE_DONNEES.md`](../data/demo_v2/MODELE_DONNEES.md) |
| `51e20f5` | 2026-11-12 | API v2 : portefeuille, fiche client, opportunités, Meeting Copilot | [`data/api/main.py`](../data/api/main.py) |
| `730b8d5` | 2026-11-12 | Questions du Meeting Copilot : une seule idée par question | [`data/demo_v2/`](../data/demo_v2/) |
| `09a857d` | 2026-11-12 | Règles de détection des opportunités (DATA-US07) | [`data/demo_v2/detection.py`](../data/demo_v2/detection.py) |
| `edb8eee` | 2026-11-12 | Grille de qualification (DATA-US09) | [`data/demo_v2/grille_qualification.json`](../data/demo_v2/grille_qualification.json) |
| `26b360a` | 2026-11-12 | Justification commerciale (DATA-US08) | [`data/demo_v2/justification.py`](../data/demo_v2/justification.py) |
| `8c59f87` | 2026-11-12 | Questions contextualisées (DATA-US10) | [`data/demo_v2/`](../data/demo_v2/) |
| `ecd755f` | 2026-11-12 | Compte rendu de rendez-vous et évaluation V1 / V2 (DATA-US11) | [`data/demo_v2/compte_rendu.py`](../data/demo_v2/compte_rendu.py), [`data/cas_test/`](../data/cas_test/) |
| `b50922e` | 2026-11-12 | Contrôle final et intégration avec l'équipe Tech (DATA-US12) | [`data/verifier_jeu.py`](../data/verifier_jeu.py), [`INTEGRATION_TECH.md`](INTEGRATION_TECH.md) |
| `5f70875` | 2026-11-13 | Livrable du vendredi : comparaison V1 / V2 et procédure de reproduction | [`COMPARAISON_V1_V2.md`](COMPARAISON_V1_V2.md) |
| `b2289c0`, `cafe832` | 2026-11-13 | Fusions avec `main` (dont la pull request n° 3) | — |

### RGPD

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `1662b3d` | 2026-11-17 | Fiche RGPD (mission O1) | [`RGPD.md`](RGPD.md) |
| `079a3bc` | 2026-11-28 | Rôles à la place des noms des responsables commerciaux (correction de l'écart 1 de la fiche RGPD) | [`fiches_clients/`](../fiches_clients/), [`ia/donnees/clients.json`](../ia/donnees/clients.json) |
| `2eae35b` | 2026-12-02 | RGPD et conformité pour les données GOR V3 | [`RGPD.md`](RGPD.md) |
| `11e1a5c` | 2026-12-02 | Correction de `project_owner_id` et noms proches de marques | [`RGPD.md`](RGPD.md), [`CONFORMITE.md`](CONFORMITE.md) |

### Sécurité

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `76669f3` | 2026-11-19 | Tests de sécurité du LLM local (mission O2) | [`SECURITE_LLM.md`](SECURITE_LLM.md) |
| `485fbd2` | 2026-11-28 | Corrections proposées pour l'API RAG et l'application de l'équipe Tech | [`propositions/`](../propositions/) |
| `a08c197` | 2026-11-28 | Rapport des corrections du 28/11 | [`RAPPORT_CORRECTIONS.md`](RAPPORT_CORRECTIONS.md) |
| `a18fea7` | 2026-12-02 | Tests de sécurité des routes GOR (identifiants piégés, droits, contact inactif, conversion sans preuve) | [`SECURITE_LLM.md`](SECURITE_LLM.md) |

### Traçabilité

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `a78aa5c` | 2026-11-19 | Traçabilité des résultats (mission O3) | [`TRACABILITE.md`](TRACABILITE.md) |
| `d7a8c43` | 2026-11-28 | Signaux S-02, S-05, S-08, S-09 et S-11 corrigés (écarts relevés par la traçabilité) | [`data/demo_v2/signals.json`](../data/demo_v2/signals.json), [`data/demo_v2/justification.py`](../data/demo_v2/justification.py) |
| `b51f525` | 2026-11-30 | Traçabilité des réponses pré-générées | [`data/precalcul/`](../data/precalcul/) |
| `354417e` | 2026-12-02 | Contrôles GOR V3 : statuts, fraîcheur, preuves, droits, et leurs tests | [`data/gor/tracabilite.py`](../data/gor/tracabilite.py), [`GOR_TRACABILITE_V3.md`](GOR_TRACABILITE_V3.md) |
| `f18fc7a` | 2026-12-02 | Fusion de la branche `data/ossama-gor-v3` | — |
| `73f81a9` | 2026-12-02 | Traçabilité des pistes, preuves et briefs GOR | [`TRACABILITE.md`](TRACABILITE.md) |

### Conformité et registre des choix

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `dd09161` | 2026-11-30 | Données, licences, nouvelle architecture et règlement européen sur l'IA | [`CONFORMITE.md`](CONFORMITE.md) |
| `772b1be` | 2026-12-02 | Alignement de la documentation sur la spécification V3, et correction du « None » du compte rendu | [`CONFORMITE.md`](CONFORMITE.md), [`data/demo_v2/compte_rendu.py`](../data/demo_v2/compte_rendu.py) |
| `13605c2` | 2026-12-02 | Registre : choix D-23, valeurs de référence du contrôle DATA V3 | [`REGISTRE_CHOIX_DONNEES.md`](REGISTRE_CHOIX_DONNEES.md) |

### Dictionnaire de données

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `662ac6d` | 2026-11-19 | Dictionnaire de données (mission O4) | [`DICTIONNAIRE_DONNEES.md`](DICTIONNAIRE_DONNEES.md) |
| `37f191d` | 2026-12-02 | Dictionnaire du modèle GOR V3 (156 champs) | [`DICTIONNAIRE_DONNEES.md`](DICTIONNAIRE_DONNEES.md) |

### Contrôle DATA V3

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `0781cfc` | 2026-12-02 | Contrôle indépendant des données GOR V3 contre le document DATA V3 | [`data/gor/controle_data_v3.py`](../data/gor/controle_data_v3.py), [`CONTROLE_DATA_V3.md`](CONTROLE_DATA_V3.md) |

### Routes `/gor/v1`

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `82b5003` | 2026-12-02 | Routes `/gor/v1` : lecture, droits, décision de démo, et leurs tests | [`data/api/gor_v1.py`](../data/api/gor_v1.py), [`data/tests/test_api_gor_v1.py`](../data/tests/test_api_gor_v1.py) |
| `f41aab6` | 2026-12-02 | Nom « GOR V3 » partout (section Swagger comprise) : les données sont celles de l'équipe | [`data/api/gor_v1.py`](../data/api/gor_v1.py) |
| `ea07efa` | 2026-12-02 | Copie du jeu GOR V3 dans le dépôt (les routes marchent sans app-hackathon), ordre de recherche du dossier, installation documentée | [`data/gor/donnees_v3/`](../data/gor/donnees_v3/), [`README.md`](../README.md) |

### Architecture

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `a296956` | 2026-12-01 | Schéma d'architecture Data / IA (état au 01/12) | [`ARCHITECTURE.md`](ARCHITECTURE.md) |
| `0c76136` | 2026-12-01 | Correction du sens d'une flèche du schéma | [`img/architecture.svg`](img/architecture.svg) |
| `eb59455` | 2026-12-02 | Schémas d'architecture au 02/12 et V3 | [`img/architecture_v3.svg`](img/architecture_v3.svg) |
| `c65bdae` | 2026-12-02 | Architecture GOR V3 : composants, état, cible | [`ARCHITECTURE.md`](ARCHITECTURE.md) |
| `7856830` | 2026-12-02 | Trajet d'une demande, liste de ce qui ne marche pas encore, et ce document de contribution | [`ARCHITECTURE.md`](ARCHITECTURE.md), [`data/api/README.md`](../data/api/README.md) |

### Vidéo

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `70bae32` | 2026-12-02 | Vidéo de démonstration du Swagger | `demo/demo_swagger_G03.mp4` (retirée, remplacée par la version montée) |
| `a86bfbd` | 2026-12-03 | Vidéo de démo Swagger montée (routes /gor/v1, données GOR V3) | [`demo/demo_swagger_gor_G03.mp4`](demo/demo_swagger_gor_G03.mp4) |

### Installation et dépendances

| Commit | Date | Ce qu'il fait | Fichiers principaux |
|---|---|---|---|
| `4c6cd61` | 2026-12-01 | Versions des dépendances fixées et `.env.example` | [`requirements.txt`](../requirements.txt), [`.env.example`](../.env.example) |
| `ab2a4e3` | 2026-12-01 | Ajout de `jsonschema` (test du schéma des signaux) | [`requirements.txt`](../requirements.txt) |
| `9bc7a2b` | 2026-12-01 | Signaux unifiés régénérés après nettoyage des références de source | [`data/schema/signaux_unifies.json`](../data/schema/signaux_unifies.json) |
| `5621a51` | 2026-12-01 | Nombre de tests réussis avec ces versions | [`requirements.txt`](../requirements.txt) |

## 2. Un choix technique

**Le contrôle DATA V3 recopie les règles du PDF au lieu de réutiliser le code qui génère les données** (`data/gor/controle_data_v3.py`, valeurs dans `data/gor/valeurs_data_v3.json`).

Pourquoi : si le contrôle réutilisait les scripts qui produisent le jeu (`web/scripts/gor`), une erreur dans ces scripts se retrouverait aussi dans le contrôle, et elle passerait inaperçue. En partant du document Product, le contrôle vérifie que les données disent bien ce que le Product a écrit.

Ce que ça a donné :

- sur le vrai jeu, **5 écarts**, tous liés aux URL des signaux (SIG-003 à SIG-005 sans `source_url`, et la piste OPP-004 qui ne repose que sur SIG-003) ;
- sur **10 erreurs injectées** volontairement dans une copie du jeu (compte « stratégique », preuve supprimée, brief donné à un autre commercial, signal trop vieux…), **10 trouvées** (`data/tests/test_controle_data_v3.py`, `test_chaque_erreur_injectee_est_trouvee`).

## 3. Une difficulté

**Le changement de jeu de données le 02/12.** L'équipe est passée du jeu de démo v2 au jeu GOR V3. Mes contrôles de traçabilité (`data/gor/tracabilite.py`) attendaient l'ancien format (un seul fichier avec une clé `relations`) : il a fallu écrire un contrôle pour le nouveau format (`controle_data_v3.py`), puis refaire RGPD, traçabilité, dictionnaire, architecture et sécurité pour les nouvelles données (commits du 02/12 ci-dessus).

Deux problèmes pratiques le même jour : le disque de l'ordinateur s'est rempli pendant les tests (plus aucune écriture possible), et une ancienne instance de l'API, lancée le matin, occupait le port 8001 et servait l'ancien code, sans les routes `/gor/v1`. Il a fallu retrouver d'où elle avait été lancée avant de l'arrêter.

## 4. Une amélioration possible

- **Prendre l'identité dans la connexion Salesforce**, au lieu du `user_id` envoyé dans la demande : aujourd'hui, l'API croit ce qu'on lui dit (voir `data/api/README.md`, « Ce qui ne marche pas encore »).
- **Enregistrer les décisions dans un journal `AuditEvent`** en base (spec GOR V3 §7.1), au lieu d'une liste en mémoire perdue au redémarrage.

## 5. Les composants du groupe dont je dépends

| Composant | Qui | Ce que j'en utilise | Pourquoi |
|---|---|---|---|
| Jeu GOR V3 et ses scripts (`web/data/gor`, `web/scripts/gor`) | Équipe Data, dépôt app-hackathon | Les 14 fichiers JSON (copiés dans `data/gor/donnees_v3/`), leur `LISEZMOI.md`, les valeurs fermées de `referentiels.mjs` et les règles de `regles.mjs` | Les routes `/gor/v1` lisent ces fichiers ; le contrôle DATA V3 les vérifie ; le dictionnaire les décrit |
| App Next.js (`app-hackathon`) | Équipe Tech | Le format des fichiers de `web/data/json` et l'export `export_app.json` | Savoir quels champs l'app attend (section « Différences » du dictionnaire) et y montrer les 2 pistes P0 |
| API RAG et Ollama (prototype v2) | Équipe Data | L'API RAG pour les tests de sécurité 1 à 4 et la pré-génération des réponses (`data/precalcul/`) ; Ollama en local pour le mode `llm_v2` du compte rendu | Prouver que le LLM tourne en local, et comparer les règles au modèle |
| Document Product DATA V3 (02/12) | Product | Les valeurs fermées, les règles et les valeurs de référence, recopiées dans `controle_data_v3.py` et `valeurs_data_v3.json` | C'est la référence du contrôle : les données doivent dire ce qu'il dit |
