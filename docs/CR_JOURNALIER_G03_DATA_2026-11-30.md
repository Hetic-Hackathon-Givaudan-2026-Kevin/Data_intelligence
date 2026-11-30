# Compte rendu journalier — Groupe 03 « Marvel » — Data — 30/11/2026

> Dépôt : `Hetic-Hackathon-Givaudan-2026-Kevin/Data_intelligence` · Défi 01 (copilote pour commerciaux juniors) · Rédigé par Amir MERAKA (Data).
> Toutes les données citées sont **fictives** (aucun vrai client ni vraie marque).

## 1. Contexte et objectifs

Le copilote prépare un commercial junior avant un rendez-vous client. Il lit la fiche du client, ses projets et des signaux (salon, appel d'offres, tendance de marché), puis il propose des opportunités.

Pour la journée, l'équipe Data avait 3 objectifs :

| # | Objectif | Pourquoi |
|---|---|---|
| O1 | Mesurer la qualité de la détection des opportunités sur **au moins 3 spécialités** différentes | Montrer au jury que la détection marche ailleurs que sur un seul cas |
| O2 | Corriger les plantages de la détection avant la PR | Ne pas livrer à Tech un moteur qui s'arrête |
| O3 | Tracer chaque donnée : d'où elle vient, pourquoi elle a été choisie, pourquoi pas une autre | Pouvoir répondre aux questions du jury |

## 2. Synthèse opérationnelle

| Chantier | État le 30/11 au soir | Livrable |
|---|---|---|
| Évaluation de la détection (O1) | ✅ Fusionnée dans `main` (PR #4) | `data/eval_detection/` |
| Correction des plantages (O2) | ✅ Fusionnée dans `main` (PR #4) | `data/demo_v2/detection.py` |
| Registre des choix de données (O3) | ✅ Fusionné dans `main` (PR #5) | `docs/REGISTRE_CHOIX_DONNEES.md` |
| Fichiers JSON pour Tech | ✅ Envoyés (zip) | `fichiers_json_tech.zip` |
| Travail d'Ossama (semaine 2) | ⏳ Branche sans PR | `data/ossama-semaine2` |
| Travail d'Evrad (semaine 2) | ⏳ Branche sans PR, mise à jour à 23 h | `data/evrad-semaine2` |

## 3. Avancement global

| Sujet | Avant le 30/11 | Le 30/11 | Reste à faire |
|---|---|---|---|
| Spécialités évaluées | 1 (cas de démo) | **4** (Boissons, Produits laitiers, Plats préparés et sauces, Hygiène et soins) | — |
| Plantages de la détection | 3 sur le jeu d'évaluation | **0** | — |
| Données tracées | Aucun registre | **19 choix** documentés + 10 questions du jury | Corriger l'écart D-04 |
| Tests automatiques | 322 | **334** passent | — |
| PR Data fusionnées | #2, #3 | **#4, #5** | Ossama, Evrad ; décider de #1 |

## 4. Travaux techniques du 30/11

| Heure | Commit | Branche / PR | Objet |
|---|---|---|---|
| 01:42 | `c41d899` | `data/evrad-semaine2` | Evrad : graphiques, KPI, tableau de bord |
| 20:50 | `bd8a94b` | PR #4 | Évaluation de la détection sur 4 spécialités |
| 21:01 | `d9612bb` | PR #4 | La détection ne plante plus quand un signal remplit deux règles |
| 21:39 | `9173674` | PR #5 | Registre des choix de données |
| 21:45 | `b1d008f` | `main` | Fusion de la PR #4 |
| 21:46 | `27b2669` | `main` | Fusion de la PR #5 |
| 22:56–23:03 | `e2e5e5e` → `d887bf5` | `data/evrad-semaine2` | Evrad : 5 envois (benchmark, mesures, rapport PDF) |

## 5. Jeu d'évaluation de la détection

Le jeu est produit par `data/eval_detection/generer_jeu.py`. Il est relancé à l'identique à chaque exécution.

| Élément | Volume | Détail |
|---|---|---|
| Spécialités | 4 | 2 en Taste & Wellbeing, 1 en Fragrance & Beauty, Boissons |
| Clients | 24 | `E-01` à `E-24`, noms inventés |
| Types de cas « vraie opportunité » | 5 | explicite, paraphrase, vocabulaire métier, double signal, marque de distributeur |
| Types de pièges | 5 | hypothèse, projet déjà engagé, négation, signal de marché seul, simple suivi de projet |
| Réponses attendues | 1 fichier | `attendu.json` (ce que la détection doit trouver) |

## 6. Résultats de la détection

| Périmètre | Précision | Rappel | F1 |
|---|---|---|---|
| **Total** | **72 %** | **50 %** | **0,59** |
| Boissons | 67 % | 44 % | 0,53 |
| Produits laitiers | 83 % | 56 % | 0,67 |
| Plats préparés et sauces | 67 % | 44 % | 0,53 |
| Hygiène et soins | 71 % | 56 % | 0,62 |

*Précision = part des opportunités proposées qui sont justes. Rappel = part des vraies opportunités trouvées.*

| Type de cas | Trouvés / attendus | Lecture |
|---|---|---|
| Explicite | 14/14 | Le mot-clé est présent, c'est toujours trouvé |
| Double signal | 3/6 | Trouvé une fois sur deux |
| Paraphrase | 1/9 | La même idée écrite autrement est presque toujours ratée |
| Vocabulaire métier | 0/6 | Les termes du métier ne sont pas reconnus |
| Marque de distributeur | 0/1 | Pas reconnue |

| Pièges | Résultat |
|---|---|
| Pièges évités | 11/18 |
| Négation (« pas de projet de… ») | 0/4 évitées : le moteur ne lit pas la négation |
| Projet déjà engagé | 1/4 évité |
| Statut juste | 18/18 |

**Avant / après la correction :** F1 de 0,52 → 0,59 ; plantages de 3 → 0.

## 7. Correction des plantages

| Problème | Cause | Correction | Test ajouté |
|---|---|---|---|
| Le moteur s'arrêtait sur 3 clients | Un signal remplissait deux règles | Un signal ne donne qu'une opportunité : celle de la première règle dans l'ordre R-01 → R-06 | `test_signal_qui_remplit_deux_regles_ne_plante_pas` |
| Signal de marché sans destinataire clair | Le moteur s'arrêtait | Rattaché seulement s'il vise une seule opportunité, sinon laissé seul | `test_signal_de_marche_ambigu_non_rattache` |

Les 2 règles sont écrites dans `regles_detection.json`, la règle et le code disent donc la même chose.

## 8. Traçabilité : registre des choix de données

| Élément | Contenu |
|---|---|
| Choix documentés | 19 (`D-01` à `D-19`) |
| Champs par choix | origine, pourquoi, options écartées et raison, preuves, limites, statut |
| Nature de chaque donnée | fictive, réelle, calculée ou choix de l'équipe |
| Questions du jury préparées | 10 (FAQ) |
| Écart ouvert | `D-04` « écart à corriger » |
| Garde-fou | Un test échoue si un fichier JSON/CSV de `data/` ou `ia/` n'est pas couvert par le registre |

Le registre se trouve dans `data/registre/registre_choix.json` et dans `docs/REGISTRE_CHOIX_DONNEES.md`.

## 9. Livrables envoyés à Tech

| Fichier | Contenu |
|---|---|
| `evaluation_detection_resume.json` | Scores globaux, par spécialité et par type de cas |
| `evaluation_detection_detail.json` | Résultat client par client |
| `fiches_clients_20.json` | 20 fiches clients fictives |
| `questions_clients_20_plan_b.json` | Questions de secours (plan B sans IA) |
| `LISEZMOI.md` | Mode d'emploi |

## 10. Qualité et tests

| Contrôle | Résultat |
|---|---|
| Tests automatiques sur `main` | **334 passent**, 0 échec |
| Nouveaux tests | 7 (évaluation) + 2 (détection) + 6 (registre) |
| Fusion à blanc de `ossama-semaine2` avec `main` | Sans conflit, 338 passent |
| Fusion à blanc de `evrad-semaine2` avec `main` (état de 23:03) | Sans conflit |
| Fusion à blanc de `schema-extraction-v1` (PR #1) | ❌ Conflit sur `.gitignore` |
| Fins de ligne Windows | Corrigé : les fichiers générés sont écrits avec `\n`, ils ne bougent plus d'un poste à l'autre |

## 11. Chiffres clés

| Indicateur | Valeur |
|---|---|
| Commits Data poussés dans `main` | 3 (+2 fusions) |
| Lignes ajoutées | ≈ 4 000 sur 18 fichiers |
| Clients du jeu d'évaluation | 24 |
| F1 global de la détection | 0,59 |
| Choix de données tracés | 19 |
| Tests | 334 |

## 12. Suivi des branches et des PR

| Branche | PR | État | Action |
|---|---|---|---|
| `data/eval-detection` | #4 | Fusionnée | Supprimer la branche |
| `data/registre-choix` | #5 | Fusionnée | Supprimer la branche |
| `amir` | #2 | Fusionnée | Supprimer la branche |
| `data/ossama-semaine2` | — | 8 commits (RGPD, sécurité LLM, traçabilité, dictionnaire, corrections) | Ossama ouvre sa PR **en premier** |
| `data/evrad-semaine2` | — | 7 commits (graphiques, KPI, rapport PDF, benchmark) | Evrad ouvre sa PR ensuite |
| `data/schema-extraction-v1` | #1 ouverte | Ancien travail « Sillage », conflit | Fermer si obsolète |

## 13. Difficultés et solutions

| Difficulté | Solution |
|---|---|
| Le moteur plantait sur certains signaux | Règle d'ordre R-01 → R-06, écrite dans les règles et testée |
| `git am` refusait le patch (« does not match index ») | Windows avait réécrit les fins de ligne : `git am --abort`, `git restore`, puis génération en `\n` |
| PR #5 créée sur la PR #4 | Fusion de #5, GitHub a marqué #4 comme fusionnée |
| Mauvais dépôt ouvert (`app-hackathon`) | Retour sur `Data_intelligence` ; `git restore package-lock.json` si la modification n'était pas voulue |

## 14. Limites et risques

| Risque | Impact | Gravité |
|---|---|---|
| Paraphrases et vocabulaire métier non reconnus (1/15) | Opportunités ratées dès que le client parle autrement | 🔴 |
| Négation non lue (0/4) | Le moteur propose ce que le client refuse | 🔴 |
| Le registre renvoie à `docs/TRACABILITE.md`, qui n'est que sur la branche d'Ossama | Lien cassé tant que sa PR n'est pas fusionnée | 🟠 |
| `benchmark_llm.md` : 1 passage mesuré sur 6 | Pas encore de comparaison qwen / gemma | 🟠 |
| Graphique G3 d'Evrad : vraies marques (PepsiCo, Danone, Nestlé) dans `scripts/figures.py` | Contraire à la règle « données fictives » | 🟠 |
| `ia/donnees/clients.json` (app de Kevin) : mêmes vraies marques | Idem, côté application | 🟠 |
| Jeu d'évaluation construit par l'équipe | Les cas reflètent ce que l'on a imaginé, pas de vrais échanges commerciaux | 🟡 |

## 15. Prochaines étapes proposées

| # | Action | Qui |
|---|---|---|
| 1 | Ouvrir et fusionner la PR `data/ossama-semaine2` | Ossama |
| 2 | Ouvrir et fusionner la PR `data/evrad-semaine2` ; remplacer les vraies marques de G3 | Evrad |
| 3 | Mesurer les 5 passages restants du benchmark (`evaluer.py`), puis lancer `benchmark_graphe.py` | Evrad |
| 4 | Ajouter des synonymes et la lecture de la négation aux règles, puis relancer l'évaluation | Amir |
| 5 | Corriger l'écart `D-04` du registre | Amir |
| 6 | Fermer la PR #1 et supprimer les 3 branches fusionnées | Amir |
| 7 | Remplacer les vraies marques dans `ia/donnees/clients.json` | Kevin |

## Méthode et limites de vérification

| Élément | Source |
|---|---|
| Commits, heures, branches | `git log` sur `origin` (heures du commit) |
| Scores | `data/eval_detection/resultats_detection.json` |
| Tests | `pytest` lancé sur `main` (334) et sur les fusions à blanc |
| État des PR | Pages GitHub collées pendant la journée |

**Non vérifié :**
- La branche d'Evrad après 23:03.
- Le fonctionnement des fichiers JSON dans l'application de Tech.
