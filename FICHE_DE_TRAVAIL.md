# Fiche de travail – Équipe Data G03

Équipe G03 « Marvel » · Défi 01 (copilote pour commerciaux juniors) · Data : Amir Meraka, Ossama Farhaoui, Evrad Marold Okoue Nfane · mise à jour le 01/12/2026.
Cette fiche sert à **suivre, reproduire et expliquer** le travail. Toutes les données sont fictives.

## 1. Les demandes et leur état

| # | Demande | État | Preuve |
|---|---|---|---|
| 1 | API RAG : le nom d'un client donne 3 questions (12/11) | ✅ Fait | `Amir239278/Gr03-Marvels-MD4`, branche `Amir` ; `docs/evaluation.md` (29/30) |
| 2 | Livrable Data du 12/11 | ✅ Fait | `LIVRABLE_DATA_G03.md` (PR #2) |
| 3 | Comparaison V1/V2 et procédure de reproduction (13/11) | ✅ Fait | `docs/COMPARAISON_V1_V2.md` (PR #3) |
| 4 | Évaluer la détection des opportunités sur **au moins 3 spécialités** | ✅ Fait | `data/eval_detection/` (PR #4) : 4 spécialités, 24 clients |
| 5 | Corriger le plantage de la détection | ✅ Fait | `data/demo_v2/detection.py` (PR #4) : 0 plantage |
| 6 | Tracer chaque donnée : d'où, pourquoi elle, pourquoi pas une autre | ✅ Fait | `docs/REGISTRE_CHOIX_DONNEES.md` (PR #5) : 19 choix |
| 7 | Fichiers JSON pour Tech | ✅ Envoyés | `fichiers_json_tech.zip` (section 6) |
| 8 | Compte rendu journalier du 30/11 | ✅ Fait | `docs/CR_JOURNALIER_G03_DATA_2026-11-30.md` (PR #6) |
| 9 | RGPD, sécurité du LLM, traçabilité, dictionnaire de données (Ossama) | ⏳ Pas encore dans `main` | Branche `data/ossama-semaine2` |
| 10 | Graphiques, KPI, tableau de bord, benchmark (Evrad) | ⏳ Pas encore dans `main` | Branche `data/evrad-semaine2` |

## 2. Comment ça marche, en 5 phrases

1. Le copilote lit la fiche d'un client, ses projets et des signaux (salon, appel d'offres, tendance de marché).
2. La **détection** applique 6 règles écrites (`R-01` à `R-06`, `regles_detection.json`) : un signal qui contient un mot-clé d'une règle donne une opportunité, sauf s'il s'agit d'une hypothèse ou d'un projet déjà engagé.
3. Un signal ne donne qu'une opportunité, celle de la première règle remplie ; un signal de marché n'est rattaché que s'il vise une seule opportunité.
4. L'**évaluation** fait tourner la détection sur 24 clients fictifs, dont on connaît à l'avance la bonne réponse (`attendu.json`), et compte ce qui est juste, manqué ou en trop.
5. Le **registre** documente chaque donnée utilisée : sa nature (fictive, réelle, calculée, choix), son origine, la raison du choix, les options écartées, les preuves et les limites.

## 3. Ce qui a été fait, fichier par fichier

| Fichier | Rôle | Pourquoi |
|---|---|---|
| `data/eval_detection/generer_jeu.py` | Fabrique les 24 clients, projets, signaux et réponses attendues | Jeu reproductible à l'identique |
| `data/eval_detection/evaluer_detection.py` | Lance la détection client par client et calcule les scores | Écrit `resultats_detection.json` et `.md` |
| `data/eval_detection/README.md` | Méthode, types de cas, constats | Expliquer les chiffres |
| `data/demo_v2/detection.py` | Moteur de détection corrigé | Ne plante plus sur un signal qui remplit 2 règles |
| `data/demo_v2/regles_detection.json` | Les règles en clair | Le code et les règles disent la même chose |
| `data/registre/registre_choix.py` | Source du registre (`D-01` à `D-19`, 10 questions du jury) | Écrit le JSON et le Markdown |
| `docs/REGISTRE_CHOIX_DONNEES.md` | Registre lisible | Répondre au jury |
| `data/tests/test_eval_detection.py`, `test_registre_choix.py`, `test_detection.py` | 15 nouveaux tests | Preuve que ça marche, résultats toujours à jour |

## 4. Reproduire de zéro (Git Bash, Windows)

Prérequis : Python 3.10 ou plus.

```bash
git clone https://github.com/Hetic-Hackathon-Givaudan-2026-Kevin/Data_intelligence.git
cd Data_intelligence
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest -q                                   # attendu : 334 passed
python data/eval_detection/generer_jeu.py             # régénère les 24 clients
python data/eval_detection/evaluer_detection.py       # jeu principal : F1 1.00 (sert à régler les règles)
python data/eval_detection/evaluer_detection.py --controle   # jeu de contrôle : F1 0.97, le chiffre à citer
python data/registre/registre_choix.py                # régénère le registre
git status                                            # attendu : aucun fichier modifié
```

Si `git status` montre des fichiers modifiés après ces commandes, les résultats du dépôt ne correspondent plus au code : relancer les tests.

## 5. Résultats de l'évaluation de la détection

Chiffre à citer : celui du **jeu de contrôle** (12 clients fictifs, écrit et figé avant de corriger les règles). Le jeu principal (24 clients) a servi à corriger les règles : son score ne prouve rien seul.

| Jeu | Précision | Rappel | F1 | Pièges évités |
|---|---|---|---|---|
| Contrôle, avant (règles du 30/11) | 50 % | 24 % | 0,32 | 6/11 |
| **Contrôle, après (01/12)** | **100 %** | **94 %** | **0,97** | **11/11** |
| Principal, avant (30/11) | 72 % | 50 % | 0,59 | 11/18 |
| Principal, après (01/12) | 100 % | 100 % | 1,00 | 18/18 |

*Précision : part des opportunités proposées qui sont justes. Rappel : part des vraies opportunités trouvées.*

| Ce qui a été corrigé le 01/12 | Effet sur le contrôle |
|---|---|
| Synonymes métier (ligne, collection, reformuler, sans lactose, réduire le sucre, trop cher…) | Paraphrases et vocabulaire métier : 9 trouvés sur 11 |
| Négation (« pas de », « aucun », « n'est pas ») | 4/4 évitées |
| Déjà engagé : projet actif qui fait le même travail sur le même produit | 2/2 évités |
| Besoin + budget dans la même phrase | 2/2 |

Limites : règles et jeux écrits par la même personne ; « une famille de sirops » encore raté ; « le client a augmenté le prix de ses boissons en magasin » donne encore une fausse alerte. Détail : `data/eval_detection/README.md`.

Historique : 30/11, F1 0,52 → 0,59 (correction du plantage) ; 01/12, F1 0,32 → 0,97 sur le contrôle.

## 6. Pour Kevin (Tech)

| Fichier envoyé | Contenu |
|---|---|
| `evaluation_detection_resume.json` | Scores globaux, par spécialité et par type de cas |
| `evaluation_detection_detail.json` | Résultat client par client |
| `fiches_clients_20.json` | 20 fiches clients fictives |
| `questions_clients_20_plan_b.json` | Questions préparées, si l'IA ne répond pas |
| `LISEZMOI.md` | Mode d'emploi |

À corriger côté Tech : `ia/donnees/clients.json` contient encore de vraies marques (PepsiCo, Danone, Nestlé). Elles doivent être remplacées par des noms inventés.

## 7. Pour le jury : questions probables

| Question | Réponse courte |
|---|---|
| Sur combien de cas avez-vous testé la détection ? | 2 jeux fictifs sur 4 spécialités : 24 clients pour régler les règles, 12 autres clients pour contrôler (17 opportunités, 11 pièges) |
| Pourquoi des clients fictifs ? | Pas d'accès aux données de Givaudan ; on connaît ainsi la bonne réponse de chaque cas (registre `D-01`, `D-19`) |
| Quelle qualité ? | Sur le jeu de contrôle : précision 100 % (aucune fausse proposition), rappel 94 % (16 opportunités trouvées sur 17), tous les pièges évités |
| Pourquoi des règles et pas une IA pour détecter ? | Explicable, rapide, testable ; chaque opportunité cite le signal et la règle qui la déclenchent (`D-10`) |
| Qu'est-ce qui rate ? | Une tournure non prévue (« une famille de sirops ») ; un mot générique peut encore créer une fausse alerte. Et les jeux sont écrits par la même personne que les règles |
| D'où vient telle donnée ? | Voir `docs/REGISTRE_CHOIX_DONNEES.md` : origine, raison, options écartées, preuves, limites |
| Comment savez-vous que ce n'est pas « réglé sur mesure » ? | Le jeu de contrôle a été écrit et figé avant de toucher aux règles, avec d'autres phrases, et n'a jamais servi à les corriger |
| Que ferez-vous ensuite ? | Un 3e jeu écrit par un autre membre, sans voir les règles ; puis faire relire les cas par un commercial |

## 8. Problèmes rencontrés et solutions

| Problème | Cause | Solution |
|---|---|---|
| La détection plantait sur 3 clients | Un signal remplissait 2 règles | Règle d'ordre `R-01` → `R-06`, écrite et testée |
| Signal de marché sans destinataire clair | Le moteur s'arrêtait | Rattaché seulement s'il vise une seule opportunité |
| `git am` refusait le patch (« does not match index ») | Windows réécrivait les fins de ligne des fichiers générés | `git am --abort`, `git restore`, puis fichiers générés en fins de ligne Unix |
| PR #5 créée sur la PR #4 | Branches empilées | Fusion de #5, GitHub a marqué #4 comme fusionnée |
| Historique de `main` réécrit le 30/11 au soir | Correction des auteurs de commits | Les branches `semaine2` doivent être replacées sur le nouveau `main` (section 9) |

## 9. Reste à faire

- [x] Évaluation de la détection sur 4 spécialités, fusionnée.
- [x] Correction du plantage, fusionnée.
- [x] Registre des choix de données, fusionné.
- [x] Compte rendu du 30/11, fusionné et partagé.
- [ ] **Ossama, Evrad** : replacer vos branches sur le nouveau `main`, puis ouvrir vos PR (Ossama en premier : le registre renvoie à son `docs/TRACABILITE.md`).
- [ ] **Evrad** : mesurer les 5 passages restants du benchmark (`benchmark_llm.md`) ; remplacer les vraies marques du graphique G3.
- [ ] **Kevin** : remplacer les vraies marques dans `ia/donnees/clients.json`.
- [x] **Amir** : synonymes, négation et « déjà engagé » ajoutés aux règles ; jeu de contrôle créé (F1 0,32 → 0,97).
- [ ] **Ossama ou Evrad** : écrire un 3e jeu de 8 clients sans regarder `regles_detection.json`, pour un contrôle vraiment indépendant.
- [ ] **Amir** : corriger l'écart `D-04` du registre (données de l'API V1).
- [ ] Décider de la PR #1 (`data/schema-extraction-v1`, ancien travail « Sillage ») : fermer ou résoudre le conflit sur `.gitignore`.
- [ ] Faire relire les questions préparées par un commercial senior.

## 10. Archive : API RAG du 12/11

L'API « nom du client → 3 questions » (RAG avec `nomic-embed-text`, `qwen2.5:1.5b`, ChromaDB, mise en ligne par ngrok) est documentée dans le dépôt `Amir239278/Gr03-Marvels-MD4`, branche `Amir`, et dans `LIVRABLE_DATA_G03.md`. Résultat : 29/30 cas réussis, format respecté 5/6 en V2, durée médiane 34 s.
