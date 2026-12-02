# Traçabilité des résultats – Opportunity Radar (G03)

Mission O3 · Ossama · Vérifié dans le code et les données le 19/11/2026. Sections 4 à 6 ajoutées le 30/11/2026 pour l'architecture décidée ce jour-là.

Un commercial doit pouvoir demander « d'où sort ce résultat ? » et obtenir une réponse. Ce document dit, pour chaque résultat de l'outil, ce qui le produit, avec quelles données, et comment le commercial en voit l'origine. Depuis le 30/11, il dit aussi **pourquoi** chaque choix a été fait (section 6).

| Section | Question à laquelle elle répond |
|---|---|
| 1 | D'où vient chaque résultat du prototype ? |
| 2 | Les 11 signaux ont-ils une source, une date et une fiabilité ? |
| 3 | Comment retrouver plus tard quel résultat a été produit ? |
| 4 | Les réponses du LLM sont pré-générées : comment rester traçable ? |
| 5 | Que voit le commercial, et comment sait-il que c'est une démo ? |
| 6 | Pourquoi a-t-on fait chaque choix ? |

Le prototype a trois briques :

- l'**API de démo v2** (`data/api/main.py`, données `data/demo_v2/`) ;
- l'**API RAG** (dépôt `Gr03-Marvels-MD4`) ;
- l'**API V1** (`ia/main.py`, données `ia/donnees/`).

## 1. Les résultats et leur origine

| Résultat | Ce qui le produit | Les données qu'il utilise | Comment le commercial voit d'où il vient |
|---|---|---|---|
| Opportunité (v2) | `data/demo_v2/detection.py` et `regles_detection.json` : règles, sans LLM. Priorité : `grille_qualification.json` | Signaux client, projets, secteur du client | `GET /v2/opportunities/{id}` renvoie les `signals` complets (du plus récent au plus ancien), `last_signal_date`, `justification.provenance` (signal, type, date, source ou « source fictive (démo) »), `reasoning` (détail du score), `priority_status` et `missing_criteria` |
| Justification (v2) | `data/demo_v2/justification.py` : règles, sans LLM. Stockée dans `opportunities.json` | Signaux de l'opportunité, projets, statut de la relation, grille de qualification, contraintes de `meeting_context.json` | Chaque phrase porte `evidence_type` (fait, hypothèse, à confirmer) et `sources`, jamais vide (`S-01`, `P-01`, `clients.json#C-01`…). Faits, hypothèses et points à confirmer sont dans des rubriques séparées |
| Justification (V1) | `ia/main.py`, `GET /justification/{id}` : calcul, sans LLM | Signaux de `ia/donnees/` | `"source": "donnees"`. Chaque fait cite dans son texte le type de source, la date et la fiabilité, mais **pas l'identifiant du signal** |
| 3 questions (API RAG) | `clients.py` de `Gr03-Marvels-MD4`, LLM local `qwen2.5:1.5b` | Sections de la fiche du client, retrouvées dans ChromaDB | Champs `source` (modele, mixte, simule), `origine` de chaque question (modele, prepare), `model`, `duree_s` et `extraits` (section, texte, score) de la réponse |
| 3 questions (Meeting Copilot v2) | `meeting_context.json`, généré par `generer_demo_v2.py`, servi par `GET /v2/opportunities/{id}/meeting` | Banque de questions (`data/questions/questions.json`), points manquants de la checklist, critères inconnus de l'opportunité | `id` (`Q-xx` = banque de questions, `O-xx-Qn` = rédigée pour la démo), `origin`, `information_sought`, `opportunity_link`. La liste `known` cite le signal qui apporte chaque point déjà connu |
| 3 questions (V1) | `ia/main.py`, `POST /questions`, LLM local | Données de l'opportunité dans `ia/donnees/` | `source` (modele, simule) et `model`. **Pas d'extraits** : on ne voit pas ce qui a été donné au modèle |
| Compte rendu (v2) | `data/demo_v2/compte_rendu.py`, `POST /v2/meetings/report`, en mode `rules_v1` (règles) ou `llm_v2` (`qwen2.5:3b` local) | Notes, réponses et points cochés du rendez-vous, opportunité | Chaque élément porte `status` (`confirmed` ou `to_verify`) et `excerpt`, le passage copié mot pour mot des notes. `generated_by` et `engine` disent quel moteur a été demandé et utilisé, et pourquoi on est revenu aux règles. `validated` dit si le commercial a validé |
| Compte rendu (V1) | `ia/main.py`, `POST /compte-rendu` | Checklist et notes | `source`, `model`, et un `statut` par élément (`confirme`, `a_verifier`). **Pas d'extrait des notes** |

### Faits et hypothèses

- **v2 : séparation complète.** Chaque signal et chaque phrase de justification porte `evidence_type`. Chaque élément du compte rendu porte `confirmed` ou `to_verify`. Une hypothèse seule ne suffit pas à créer une opportunité.
- **API RAG : séparation dans la consigne seulement.** Le prompt interdit de présenter une hypothèse comme un fait, mais la réponse ne dit pas si une question part d'un fait ou d'une hypothèse.
- **V1 :** la justification sépare `faits`, `hypotheses` et `a_confirmer`.

### Ce qui manque

1. **API RAG : aucun lien entre une question et l'extrait qui l'a inspirée.** Le commercial voit les 6 sections données au modèle, mais pas laquelle justifie chaque question.
   > Recommandation : demander au modèle d'indiquer la section utilisée pour chaque question, et vérifier qu'elle fait partie des `extraits`.
   >
   > **Mise à jour du 30/11.** Avec les réponses pré-générées, ce lien est ajouté à la relecture : une réponse ne peut pas être validée sans la section qui justifie chaque question (section 4, règle R6).
2. **API V1 : moins traçable que la v2.** Les questions n'ont pas d'extraits, le compte rendu n'a pas d'extraits des notes, et la justification ne cite pas l'identifiant des signaux.
   > Recommandation : aligner la V1 sur le format de la v2, ou montrer la v2 au jury.

## 2. Vérification des signaux (`data/demo_v2/signals.json`)

**Méthode.** Contrôle des 11 signaux, champ par champ, d'après `data/demo_v2/MODELE_DONNEES.md` : source (`source_type`, `source_ref`), date (`source_date`), fiabilité (`confidence`), nature (`evidence_type`), source réelle ou fictive (`is_real_source`). Contrôle complémentaire : `python data/verifier_jeu.py` affiche `7/7 contrôles OK`.

| Signal | Type de source | Date | Fiabilité | Nature | Source réelle | `source_ref` |
|---|---|---|---|---|---|---|
| S-01 | meeting_report | 2026-11-05 | high | fact | non | **vide** |
| S-02 | market_trend | 2022-12-31 | medium | fact | oui | `signaux_marche.json#OPP-01` |
| S-03 | project_history | 2026-10-20 | medium | fact | non | `projects.json#P-01` |
| S-04 | client_request | 2026-10-22 | high | fact | non | **vide** |
| S-05 | market_trend | 2022-12-31 | low | hypothesis | oui | `signaux_marche.json#OPP-05` |
| S-06 | project_history | 2026-06-30 | high | fact | non | `projects.json#P-06` |
| S-07 | meeting_report | 2026-10-28 | high | fact | non | **vide** |
| S-08 | commodity_price | 2026-09-30 | medium | fact | oui | URL INSEE |
| S-09 | company_report | 2026-01-29 | medium | fact | oui | Rapport intégré Givaudan 2025, pp. 49-50 |
| S-10 | project_history | 2026-09-21 | medium | fact | non | `projects.json#P-07` |
| S-11 | regulation | 2012-10-02 | high | fact | oui | URL de la Commission européenne |

**Résultat.**

- 11 signaux sur 11 ont une date au bon format, une fiabilité, une nature et une opportunité rattachée.
- 10 faits et 1 hypothèse (S-05).
- Les 5 sources réelles ont toutes une `source_ref` (règle 4 du modèle de données respectée). Les références internes existent : les projets `P-01`, `P-06`, `P-07` et les entrées `OPP-01`, `OPP-05` de `signaux_marche.json`.

**Signaux incomplets.**

> **Mise à jour du 28/11/2026.** S-09 a maintenant l'adresse publique du rapport, S-08 et S-11 ne citent plus de disque local, et « pourquoi maintenant » signale S-02 et S-05 comme données anciennes. S-01, S-04 et S-07 restent sans référence (fictifs). Détail : `docs/RAPPORT_CORRECTIONS.md`.

| Signal | Ce qui manque | Ce qu'il faudrait faire |
|---|---|---|
| S-01, S-04, S-07 | Pas de `source_ref` (comptes rendus et demande client). C'est autorisé parce que ces signaux sont fictifs, mais le commercial n'a rien à ouvrir | En vrai : un lien vers le compte rendu ou la demande dans le CRM |
| S-09 | Référence à un PDF (titre et pages), sans lien ni fichier dans le dépôt | Ajouter l'adresse publique du rapport |
| S-08, S-11 | L'adresse publique fonctionne, mais l'échantillon cité est sur un disque local (`D:/open_data/...`), absent du dépôt | Mettre l'échantillon dans le dépôt, ou retirer la mention du disque local |
| S-02, S-05 | Tendance de marché arrêtée au 2022-12-31, presque 4 ans avant la date de référence du jeu (2026-11-12). La date est visible, mais la justification la cite dans « pourquoi maintenant » | Signaler l'âge de la donnée dans la phrase, ou chercher une période plus récente |

## 3. Journal des appels (recommandation)

C'est une recommandation écrite : rien n'est codé.

> **Mise à jour du 30/11.** La table `journal_appels` est maintenant proposée dans `data/precalcul/schema.sql`, avec deux ajouts : `reponse_id` (quelle réponse pré-générée a été servie) et la source `cache`. Le journal doit aller dans PostgreSQL, pas dans un fichier : sur l'hébergement gratuit de Render, les fichiers locaux sont perdus à chaque mise en veille ou redémarrage (section 6).

À chaque utilisation de l'outil, l'API ajoute une ligne à un journal, avec seulement :

| Champ | Exemple | Pourquoi |
|---|---|---|
| Date et heure | `2026-11-19T12:25:03+01:00` | Savoir quand le résultat a été produit |
| Route | `/questions-client` | Savoir quel résultat a été produit |
| Client | `4` (identifiant, pas le nom) | Retrouver la fiche utilisée |
| Modèle | `qwen2.5:1.5b`, ou `null` sans LLM | Savoir quelle IA a écrit |
| Source | `modele`, `mixte`, `simule`, `donnees`, `rules_v1`, `llm_v2` | Savoir si l'IA, les règles ou le plan B ont répondu |
| Durée | `27.5` (secondes) | Suivre le temps de réponse |
| Code de réponse | `200` | Repérer les erreurs |

Exemple de ligne (valeurs du test 2 de `SECURITE_LLM.md`) :

```json
{"date": "2026-11-19T12:25:03+01:00", "route": "/questions-client", "client_id": "4", "model": "qwen2.5:1.5b", "source": "modele", "duree_s": 27.5, "code": 200}
```

**Jamais dans le journal :** le contenu des notes, les réponses du client, le texte des questions, les extraits de fiche, ni aucun nom de personne. Le journal sert à retrouver l'origine d'un résultat, pas à en garder une copie (minimisation, voir `RGPD.md`).

**Ce qu'il permettrait :** répondre à « d'où vient ce résultat ? » à partir de la date et du client, mesurer la part de réponses en plan B, et suivre les temps de réponse.

**Durée de conservation :** à définir avec le DPO de Givaudan. Si un identifiant de commercial est ajouté, pour contrôler les accès, le journal devient une donnée personnelle (voir `RGPD.md`).

## 4. Réponses pré-générées (architecture du 30/11)

**Pourquoi.** Le modèle `qwen2.5:1.5b` met 34 s en moyenne (50 s au pire) pour rédiger 3 questions (`LIVRABLE_DATA_G03.md`, mesure du 12/11) et pèse environ 1 Go. L'hébergement gratuit de Render donne 512 Mo de mémoire. L'équipe a donc décidé le 30/11 que la démo en ligne montre des réponses générées à l'avance et enregistrées en base.

**Le risque.** Une réponse enregistrée perd son contexte : on ne sait plus quand elle a été produite, par quel modèle, à partir de quoi, ni si quelqu'un l'a vérifiée. Pour l'éviter, chaque réponse garde son origine. Outils : `data/precalcul/` (mode d'emploi dans son `README.md`).

### Ce que chaque réponse garde

| Champ | Pourquoi |
|---|---|
| `id` (`RP-<client>-<n>`, jamais réutilisé) | Citer une réponse précise, dans le journal ou dans une discussion |
| `demande` et `route` | Rejouer exactement le même appel à l'API RAG |
| `source`, `model`, `origine` de chaque question | Savoir si l'IA, l'équipe Data (questions préparées) ou les deux ont écrit |
| `extraits` (section, texte, score) et `modele_embeddings` | Savoir ce qui a été donné au modèle |
| `duree_s` et `genere_le` | Savoir quand la réponse a été produite, et combien de temps elle aurait pris en direct |
| `statut`, `verifie_par`, `verifie_le`, `commentaire` | Savoir si une personne l'a relue, quand, et pourquoi elle a été rejetée |
| `justifiee_par` pour chaque question | La section de la fiche qui justifie la question (le manque n° 1 de la section 1) |

### Les règles, et où elles sont contrôlées

| Règle | Contenu | Contrôlée par |
|---|---|---|
| R1 | Tous les champs ci-dessus sont présents | `verifier_cache.py` ; colonnes `NOT NULL` |
| R2 | `source` colle avec `model` : `simule` ⇔ pas de modèle | `verifier_cache.py` ; contrainte `r2_model_selon_source` |
| R3 | 3 questions, chacune finit par « ? » | `verifier_cache.py` ; contrainte `r3_trois_questions` |
| R4 | Au moins un extrait de la fiche | `verifier_cache.py` ; contrainte `r4_au_moins_un_extrait` |
| R5 | Dates ISO 8601 avec fuseau horaire | `verifier_cache.py` ; colonnes `timestamptz` |
| R6 | Une réponse validée dit qui l'a relue, quand, et quelle section justifie chaque question | `verifier_cache.py` ; contrainte `r6_validee_relue` |
| R7 | `verifie_par` est un rôle (Data, Tech, Product, Business), jamais un nom (`RGPD.md`) | `verifier_cache.py` ; `CHECK` sur la colonne |
| R8 | Une seule réponse validée par client et par route | `verifier_cache.py` ; index unique `r8_une_validee_par_client` |
| R9 | Avant la démo, plus rien « à vérifier » | `verifier_cache.py --demo` |

Les règles sont contrôlées deux fois : par le script avant l'envoi à Tech, puis par la base elle-même, qui refuse une ligne non traçable. Testé le 30/11 : 15 tests (`data/tests/test_precalcul.py`) et `schema.sql` sur PostgreSQL 16 (une réponse sans extrait, une réponse validée sans relecteur, un prénom dans `verifie_par` et une 2e réponse validée pour le même client sont refusés).

### Le circuit d'une réponse

1. **Générer** : `precalculer.py` appelle l'API RAG pour chaque client. Statut `a_verifier`.
2. **Relire** : une personne de l'équipe lit les questions et les extraits, remplit `justifiee_par`, puis met `validee` ou `rejetee` (avec la raison).
3. **Contrôler** : `verifier_cache.py --demo`.
4. **Charger** : `schema.sql`, puis les `INSERT` produits par `verifier_cache.py --sql`.
5. **Afficher** : le front lit seulement la vue `reponses_affichables` (réponses validées) et montre la phrase de provenance.
6. **Journaliser** : chaque affichage ajoute une ligne à `journal_appels`, avec `reponse_id` et `source = cache`.

**Ce que la pré-génération apporte à la traçabilité.** En direct, personne ne relit une réponse avant que le commercial la voie. Pré-générée, chaque réponse montrée a été relue, et le lien question → section de la fiche existe.

## 5. Ce que voit le commercial

> À compléter avec le détail fonctionnel du widget Salesforce que Product envoie le 30/11 au soir. Le principe ne change pas : chaque information affichée doit pouvoir répondre à « d'où ça vient ? ».

| Information affichée | D'où elle vient | Ce que le commercial voit de son origine |
|---|---|---|
| Nombre d'opportunités (widget) | `detection.py` et `regles_detection.json` : règles, sans LLM | Le nombre est cliquable et mène au détail de chaque opportunité |
| Détail d'une opportunité | `GET /v2/opportunities/{id}` | `justification.provenance` : pour chaque signal, son type, sa date et sa source, ou « source fictive (démo) ». Chaque phrase est marquée fait, hypothèse ou à confirmer. « Donnée ancienne » si le signal date de plus d'un an avant le plus récent |
| Questions pour préparer le rendez-vous | Vue `reponses_affichables` (section 4) | La phrase de provenance, sous les questions, et la section de la fiche qui justifie chaque question |
| Compte rendu | `POST /v2/meetings/report` | Pour chaque élément : `confirmed` ou `to_verify`, et le passage des notes copié mot pour mot |

**Phrase de provenance** (produite par `libelle()` dans `verifier_cache.py`), par exemple :

> Réponse pré-générée le 01/12/2026 à 10:02 par le modèle qwen2.5:1.5b, à partir de 6 extraits de la fiche client. Relue par l'équipe Data le 01/12/2026. Démo : réponse préparée à l'avance, pas générée en direct.

**Bandeau de démo.** Le 30/11, le formateur a demandé d'indiquer dans l'interface que la démo ne reproduit pas l'expérience réelle. Proposition de texte, en haut de chaque écran :

> Démo : clients et données fictifs. Les questions ont été préparées à l'avance par l'IA, puis relues par l'équipe. Dans l'outil réel, elles seraient générées au moment de la demande.

## 6. Registre des choix

Chaque choix avec sa raison, sa preuve et ce qu'il coûte. À compléter à chaque nouvelle décision.

| Choix | Pourquoi | Preuve | Ce qu'on perd ou ce qu'il faut surveiller |
|---|---|---|---|
| Détection et justification des opportunités par règles, sans LLM | Le même jeu de données donne toujours le même résultat, et chaque phrase cite ses sources | Section 1 ; tests de `data/tests/` | Moins souple : une situation non prévue par les règles n'est pas détectée |
| RAG sur les fiches clients (ChromaDB, `nomic-embed-text`) | Le modèle ne voit que la fiche du bon client (filtre `client_id`), jamais un autre client | Recherche : 12 cas sur 12 (12/11, `LIVRABLE_DATA_G03.md`) | Avec 6 sections par fiche et `CLIENTS_TOP_K = 6`, le modèle reçoit toute la fiche : la recherche ne sert qu'à ordonner les sections |
| `qwen2.5:1.5b` avec un format JSON imposé | Le format imposé rend les réponses exploitables ; ce modèle est plus rapide que `gemma2:2b` (environ 45 s contre 70 s, mesures du 12/11 avant le format imposé) | 5 cas sur 6 avec le format imposé, contre 0 sur 6 sans (12/11) | 34 s en moyenne, 50 s au pire ; 1 cas sur 6 a besoin d'une question préparée |
| Questions qui emploient le vocabulaire interne écartées | Une question doit pouvoir être posée telle quelle au client | Test réel du 12/11 sur PepsiCo : 1 question sur 3 inutilisable (« opportunités à qualifier ») | Une bonne question peut être écartée à tort si elle contient un mot de la liste |
| Plan B : questions préparées par l'équipe Data | La démo n'est jamais vide, même si le modèle échoue | `source` = `mixte` ou `simule`, `origine` = `prepare` | Les questions préparées ne s'adaptent pas aux nouvelles informations |
| Réponses du LLM pré-générées (30/11) | Le modèle (environ 1 Go) ne tient pas dans les 512 Mo de Render gratuit, et 34 à 50 s d'attente sont trop longues pour une démo | Section 4 ; [documentation Render](https://render.com/docs/free) | La démo n'est pas en direct : compensé par la date, le modèle et le bandeau de démo |
| Relecture humaine avant affichage | Chaque réponse montrée a été vérifiée, et chaque question est reliée à une section de la fiche | Règles R6 et R9 ; vue `reponses_affichables` | Du temps de relecture (6 clients) ; à refaire après chaque régénération |
| PostgreSQL pour les données et le journal | La base refuse elle-même une ligne non traçable (contraintes) | `data/precalcul/schema.sql`, testé sur PostgreSQL 16 | La base gratuite de Render expire 30 jours après sa création : vérifier où elle est hébergée avant le 4/12 |
| Journal en base, pas dans un fichier | Sur Render gratuit, les fichiers locaux sont perdus à chaque mise en veille (après 15 min sans visite) ou redémarrage | [Documentation Render](https://render.com/docs/free) | Rien |
| Rôles plutôt que noms (`verifie_par`, journal, responsables commerciaux) | Minimisation des données personnelles | `RGPD.md` ; règle R7 | On ne sait pas quelle personne a relu, seulement quelle équipe |
| Journal sans contenu (ni notes, ni questions, ni noms) | Retrouver l'origine d'un résultat sans en garder une copie | Section 3 ; `RGPD.md` | Pour relire le texte, il faut passer par `reponse_id` dans `reponses_precalculees` |
| « Donnée ancienne » au-delà d'un an | Une tendance de 2022 ne doit pas justifier « pourquoi maintenant » sans prévenir | `justification.py` (`AGE_MAX_JOURS = 365`), correction du 28/11 | Le seuil d'un an est un choix de l'équipe, pas une norme |

## 7. Passage à la spécification V3 (02/12)

La V3 remplace les 3 questions par un brief en 6 blocs, et elle généralise les preuves. Les règles du pré-calcul restent valables pour le prototype actuel. Voici ce qui changera.

| Aujourd'hui | Dans la V3 | À faire |
|---|---|---|
| R3 : exactement 3 questions (contrainte `r3_trois_questions`) | De 0 à 3 questions, seulement pour combler une inconnue précise (GOR V3, §5.3) | Assouplir R3 et la contrainte quand le moteur de préparation V3 sera défini |
| R4 : au moins un extrait par réponse | Chaque phrase factuelle a ses `evidence_ids` (§9.3) | Passer d'extraits par réponse à des preuves par phrase |
| R2 : modèle et date selon la source | `generated_at` et version du modèle et du prompt (§5.4) | Ajouter la version du prompt |
| R6 : une réponse validée a été relue | Le commercial vérifie et décide (§0.2) | Inchangé |
| Table `journal_appels` | Entité `AuditEvent` : utilisateur, action, résultat (§7.1) | Ajouter `user_id`, `action` et `outcome` |
| Statut d'une réponse (`a_verifier`, `validee`, `rejetee`) | Statut de la piste propre à chaque commercial, de `NEW` à `CONVERTED` (Réponses DATA, §6.8) | À gérer côté piste, pas côté réponse |

Les contrôles V3 (statuts et dormance, fraîcheur des signaux, preuves, droits d'accès) sont dans `data/gor/tracabilite.py`, sur la branche `data/ossama-gor-v3`. Ils sont documentés dans `docs/GOR_TRACABILITE_V3.md`.
