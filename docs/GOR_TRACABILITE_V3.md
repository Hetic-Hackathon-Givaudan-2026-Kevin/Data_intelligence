# Traçabilité GOR V3 : statuts, fraîcheur, preuves et droits

> Depuis le 02/12, l'équipe utilise les données GOR d'Amir (`app-hackathon/web/data/gor`), qui se contrôlent avec `data/gor/controle_data_v3.py` (rapport : `docs/CONTROLE_DATA_V3.md`). Les fonctions de `data/gor/tracabilite.py` appliquent les mêmes règles, mais `controler_jeu` attend l'ancien format : un seul fichier JSON avec les clés `accounts`, `projects`, `signals`, `evidence`, `relations` et `contacts`, alors que les données d'Amir sont en fichiers séparés (avec `project_relations.json`).

Auteur : Ossama Farhaoui (Data, traçabilité et conformité) · 02/12/2026

Cette brique **contrôle** ce que produisent le jeu de données et le rapprochement entre projets. Elle ne les construit pas. Elle applique les règles de « GOR — Réponses DATA » (DATA V3) et de la spécification GOR V3.

- Code : `data/gor/tracabilite.py` (bibliothèque standard, Python 3.11)
- Tests : `data/tests/test_gor_tracabilite.py` (47 tests, sur le jeu fictif de DATA V3)
- Contrôle d'un jeu complet : `python data/gor/tracabilite.py jeu.json 2026-12-02`

Chaque fonction de contrôle renvoie une liste de problèmes. Une liste vide veut dire que l'objet est conforme.

## 1. Ce que la brique vérifie

| Sujet | Règle appliquée | Fonction | Source |
| --- | --- | --- | --- |
| Valeurs fermées | Scénarios, situations de compte, objectifs, niveaux, fraîcheur, statuts : valeurs en anglais, libellés en français | constantes du module | DATA V3 §6 |
| Statut d'un projet | 8 valeurs fermées. `SUCCESSFUL` exige un résultat, une preuve et une date. `BLOCKED` exige un obstacle et une catégorie de blocage parmi 9. `SUSPENDED` exige un motif et une date. `CLOSED` n'est jamais une réussite | `verifier_projet`, `est_reference_reussie` | DATA V3 §3.1-3.2 |
| Dormance | Calculée, jamais saisie : moins de 90 j actif, de 90 à 179 j inactif, 180 j et plus dormant. Le statut métier ne change pas | `activity_status` | DATA V3 §3.2 |
| Situation d'un compte | Cohérente avec ses projets. `STRATEGIC_CUSTOMER` est refusé. Un prospect n'a pas de besoin non confirmé | `verifier_compte` | DATA V3 §1.2, §4, §10 |
| Fraîcheur d'un signal | Âge mesuré avec `published_at`, jamais avec `collected_at`. Fenêtre par type : 90 j pour un lancement, 365 j pour une réglementation… | `freshness_status` | DATA V3 §5.1, §5.3 |
| Signal notifiable | Source, URL, dates, compte identifié, fiabilité, statut `VALIDATED`, et dans sa fenêtre | `verifier_signal`, `est_notifiable` | DATA V3 §5.2, GOR V3 §8.5 |
| Déduplication | Même compte, même type, même date de publication et même titre = un seul événement. Une nouvelle collecte d'un ancien article n'est pas un nouveau signal | `cle_dedup`, `dedupliquer` | DATA V3 §5.3 |
| Double notification | Un même événement n'est jamais notifié deux fois au même commercial | `JournalNotifications` | DATA V3 §5.3 |
| Preuve | Identifiant, système, enregistrement, champ, document ou URL, dates, validation, fiabilité, droits d'accès | `verifier_preuve` | DATA V3 §9.1, GOR V3 §7.1 |
| Droits sur une preuve | Visible seulement par les utilisateurs autorisés, jusqu'à l'affichage | `preuve_visible` | GOR V3 §0.7, §11 |
| Recommandation | Chaque phrase est un FAIT, un RAPPROCHEMENT ou une HYPOTHESE. Un fait ou un rapprochement sans preuve valide et visible est refusé. Les deux axes (pertinence commerciale, solidité des preuves) sont obligatoires et séparés. Aucune formulation de garantie | `verifier_recommandation` | GOR V3 §3.6, §9.3, DATA V3 §2 |
| Relation entre projets | Au moins 2 dimensions communes en dehors du secteur, avec une explication et les deux axes | `verifier_relation` | DATA V3 §8.1 |
| Contacts | Seulement les contacts actifs, autorisés, d'un compte dont l'utilisateur est propriétaire | `contacts_visibles` | DATA V3 §7.4 |

## 2. Propositions à valider avec le Product

DATA V3 ne fixe pas ces points. La brique applique une proposition, facile à changer :

1. **Seuil `AGING`** : un signal « approche de la limite » au-delà de 80 % de sa fenêtre (72 jours pour un lancement). Constante `PART_AGING`.
2. **Règle de `evidence_strength`** : `HIGH` avec au moins 2 preuves validées de fiabilité `HIGH`, `MEDIUM` avec au moins 1 preuve validée, `LOW` sinon. Fonction `force_des_preuves`.
3. **Statut de validation d'une preuve** : `VALIDATED`, `PENDING` ou `REJECTED`.
4. **Politique d'accès d'une preuve** : `PUBLIC`, `ACCOUNT_OWNER`, `INTERNAL_REFERENCE` (projet d'un autre compte, montré seulement s'il est validé comme référence présentable) ou `RESTRICTED` (liste d'utilisateurs). En production, ces droits viennent de Salesforce, Pegasus et Atlas.
5. **Mots de garantie refusés** : « garanti », « fonctionnera », « assuré », « sans risque »… Liste `MOTS_DE_GARANTIE`.

## 3. Points relevés dans le jeu de DATA V3

1. **SIG-004 et SIG-005 n'ont pas d'URL source** (SIG-003 indique seulement « URL fictive »). Sans URL, un signal ne peut pas être notifié (GOR V3 §8.5). Proposition : ajouter des URL fictives en `.test`, un domaine réservé qui n'existe jamais.
2. **Le scénario P0 dépend d'un droit d'accès.** La preuve du projet réussi `PRJ-001` appartient au compte de FreshWave (propriétaire `USER-001`). Le commercial de VitaSpring (`USER-002`) ne peut la voir que si les métiers ont validé ce projet comme référence présentable (GOR V3 §15.4). Dans les tests, elle est marquée `INTERNAL_REFERENCE` avec `reference_validated = true`.
3. **`PRJ-001` n'a pas de `last_activity_at`** dans la fiche du compte A01, seulement `last_updated_at = 2025-10-05`. L'exemple de la section 8 donne `2025-09-30` : c'est la date utilisée dans les tests.
4. **CON-006 est « INACTIVE » dans le tableau des contacts**, alors que le modèle prévoit un booléen `is_active`. Il faut l'écrire `is_active: false`.

## 4. Format attendu par `controler_jeu`

Un fichier JSON avec ces listes (toutes facultatives) :

```json
{"accounts": [], "projects": [], "signals": [], "evidence": [], "relations": [], "contacts": []}
```

Les noms de champs sont ceux de DATA V3 (`account_id`, `project_status`, `blocker_category`, `published_at`, `matching_dimensions`…). Le rapport liste les problèmes par catégorie, puis l'`activity_status` de chaque projet et le `freshness_status` de chaque signal. Le script sort avec le code 1 s'il trouve au moins un problème.
