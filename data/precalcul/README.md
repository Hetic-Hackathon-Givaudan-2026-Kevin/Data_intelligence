# Réponses pré-générées et traçables

> **Statut V3 (02/12).** Ce circuit produit 3 questions par client, comme la V2. La spécification V3 remplace ces questions par un brief en 6 blocs, avec de 0 à 3 questions seulement si elles sont utiles. La règle R3 et la contrainte `r3_trois_questions` seront assouplies quand le moteur de préparation V3 sera défini (`docs/TRACABILITE.md`, section 7). En attendant, ne pas lancer la pré-génération en masse.

Le modèle `qwen2.5:1.5b` met 34 s en moyenne (50 s au pire) pour rédiger 3 questions, et il ne tient pas sur l'hébergement gratuit (512 Mo de mémoire). Décision d'équipe du 30/11 : la démo en ligne montre des réponses **générées à l'avance**, enregistrées en base.

Le risque : qu'on ne sache plus d'où vient une réponse, quand elle a été produite, ni si quelqu'un l'a vérifiée. Ce dossier garantit que chaque réponse garde son origine. Les règles sont détaillées dans `docs/TRACABILITE.md` (section 4).

| Fichier | Rôle |
|---|---|
| `precalculer.py` | Appelle l'API RAG pour chaque client et enregistre la réponse avec son origine dans `reponses_precalculees.json` |
| `verifier_cache.py` | Refuse toute réponse sans origine (règles R1 à R9). Écrit aussi les `INSERT` pour PostgreSQL |
| `schema.sql` | Tables PostgreSQL : `reponses_precalculees`, la vue `reponses_affichables` (seulement les réponses relues) et `journal_appels` |

Aucune bibliothèque à installer : seulement Python 3.10 ou plus.

## 1. Générer

1. Lancer l'API RAG (dépôt `Gr03-Marvels-MD4`), avec Ollama : `python api.py` (adresse `http://127.0.0.1:8000`).
2. Depuis la racine de ce dépôt :

```bash
python data/precalcul/precalculer.py
```

Si l'API tourne sur un autre port : `--api http://127.0.0.1:8001`. Pour quelques clients seulement : `--clients PepsiCo Danone`. Si l'API a une clé, la mettre dans la variable `API_KEY` avant.

Chaque réponse arrive avec `"statut": "a_verifier"`. Relancer le script remplace les réponses pas encore relues. Il ne touche jamais une réponse validée (sauf `--remplacer`).

## 2. Relire (une personne de l'équipe)

Ouvrir `reponses_precalculees.json`. Pour chaque réponse :

1. Lire les 3 questions et les `extraits` de la fiche.
2. Pour chaque question où `"origine": "modele"`, écrire dans `justifiee_par` le nom de la section qui la justifie, tel qu'il apparaît dans `extraits` (par exemple `"À confirmer"`). Les questions préparées sont déjà remplies (`fiche:questions_preparatoires`).
3. Si les questions sont bonnes : `"statut": "validee"`, `"verifie_par": "Data"` (un rôle, jamais un prénom), `"verifie_le": "2026-12-01T11:00:00+01:00"`.
4. Sinon : `"statut": "rejetee"` et la raison dans `"commentaire"`, puis relancer `precalculer.py` pour ce client.

C'est l'étape qui manquait à l'API RAG : on ne savait pas quel passage de la fiche justifie chaque question. Ici, une réponse ne peut pas être validée sans ce lien.

## 3. Contrôler

```bash
python data/precalcul/verifier_cache.py data/precalcul/reponses_precalculees.json
python data/precalcul/verifier_cache.py data/precalcul/reponses_precalculees.json --demo   # avant la démo
```

`--demo` exige qu'il ne reste plus rien « à vérifier ».

## 4. Donner à Tech

```bash
python data/precalcul/verifier_cache.py data/precalcul/reponses_precalculees.json --sql data/precalcul/cache.sql
```

Dans PostgreSQL (Supabase : éditeur SQL), lancer `schema.sql` une fois, puis `cache.sql`. Les deux peuvent être relancés sans erreur.

Le front lit **seulement** la vue `reponses_affichables` : une réponse non relue ne peut pas s'afficher. Sous chaque réponse, il affiche la phrase de provenance (`libelle()` dans `verifier_cache.py`), par exemple :

> Réponse pré-générée le 01/12/2026 à 10:02 par le modèle qwen2.5:1.5b, à partir de 6 extraits de la fiche client. Relue par l'équipe Data le 01/12/2026. Démo : réponse préparée à l'avance, pas générée en direct.

## Tests

```bash
pytest data/tests/test_precalcul.py
```

Les 15 tests tournent sans Ollama ni API RAG : une fausse API répond pendant le test. `schema.sql` a été testé sur PostgreSQL 16 : il refuse une réponse sans extrait, une réponse validée sans relecteur, un nom de personne dans `verifie_par`, et deux réponses validées pour le même client.
