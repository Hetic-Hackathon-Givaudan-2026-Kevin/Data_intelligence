# Registre des choix de données – Opportunity Radar (G03)

Mis à jour le 2026-12-01. Généré par `data/registre/registre_choix.py` : ne pas modifier à la main.

Pour chaque donnée : d'où elle vient, pourquoi elle a été choisie, ce qui a été écarté et pourquoi, la preuve dans le dépôt, et ses limites. Complète `docs/TRACABILITE.md`, qui dit d'où vient chaque résultat de l'outil.

## Questions du jury

| Question | Où est la réponse |
|---|---|
| Pourquoi des données fictives ? | [D-01](#d-01), [D-09](#d-09) |
| D'où viennent les chiffres de marché, et pourquoi 2020→2022 ? | [D-05](#d-05) |
| Pourquoi l'INSEE et pas Eurostat ? | [D-06](#d-06) |
| Pourquoi des règles et pas une IA pour détecter les opportunités ? | [D-10](#d-10), [D-11](#d-11) |
| Pourquoi ce modèle d'IA, et pourquoi en local ? | [D-14](#d-14), [D-16](#d-16) |
| Pourquoi les embeddings et pas une simple recherche par mots ? | [D-15](#d-15) |
| Pourquoi le compte rendu n'utilise pas l'IA par défaut ? | [D-17](#d-17) |
| Que se passe-t-il si l'IA ne répond pas ? | [D-18](#d-18) |
| Comment savez-vous que la détection est pertinente ? | [D-19](#d-19), [D-10](#d-10) |
| Qu'est-ce qui reste à corriger ? | [D-04](#d-04), [D-10](#d-10), [D-16](#d-16), [D-19](#d-19) |

## Vue d'ensemble

| Id | Thème | Donnée ou choix | Nature | Statut |
|---|---|---|---|---|
| [D-01](#d-01) | Clients | Clients, projets, opportunités et rendez-vous fictifs | Inventé par l'équipe | en place |
| [D-02](#d-02) | Clients | 3 clients de démo aux profils différents | Inventé par l'équipe | en place |
| [D-03](#d-03) | Clients | Jeu de démo v1 (8 clients, 12 opportunités, 36 questions) | Inventé par l'équipe | en place |
| [D-04](#d-04) | Clients | Données de l'API V1 (dossier ia/donnees) | Inventé par l'équipe | ⚠️ écart à corriger |
| [D-05](#d-05) | Signaux | Tendances de marché Open Food Facts | Source publique réelle | en place |
| [D-06](#d-06) | Signaux | Prix du sucre importé (INSEE, IPPMP, idbank 010002028) | Source publique réelle | en place |
| [D-07](#d-07) | Signaux | Liste européenne des arômes autorisés (règlement 1334/2008) | Source publique réelle | en place |
| [D-08](#d-08) | Signaux | Rapport intégré Givaudan 2025 | Source publique réelle | en place |
| [D-09](#d-09) | Signaux | Comptes rendus de rendez-vous fictifs (30 cas, graine 42) | Inventé par l'équipe | en place |
| [D-10](#d-10) | Détection | Détection des opportunités par règles, sans IA | Choix de méthode ou d'outil | en place |
| [D-11](#d-11) | Détection | Un signal sert une fois par famille : un besoin produit et une contrainte de budget | Choix de méthode ou d'outil | en place |
| [D-12](#d-12) | Détection | Grille de qualification et priorité | Choix de méthode ou d'outil | en place |
| [D-13](#d-13) | Questions | Banque de 36 questions (12 opportunités) | Inventé par l'équipe | en place |
| [D-14](#d-14) | Modèles | IA en local avec Ollama, sans API externe | Choix de méthode ou d'outil | en place |
| [D-15](#d-15) | Modèles | Recherche par embeddings nomic-embed-text plutôt que TF-IDF | Choix de méthode ou d'outil | en place |
| [D-16](#d-16) | Modèles | Génération qwen2.5:1.5b dans l'API RAG | Choix de méthode ou d'outil | en place |
| [D-17](#d-17) | Modèles | Compte rendu par règles par défaut, qwen2.5:3b en option | Choix de méthode ou d'outil | en place |
| [D-18](#d-18) | Modèles | Plan B : questions préparées et relues | Choix de méthode ou d'outil | en place |
| [D-19](#d-19) | Évaluation | Évaluation de la détection sur 4 spécialités (24 clients) | Inventé par l'équipe | en place |
| [D-20](#d-20) | Évaluation | Jeu de contrôle de la détection (12 clients) | Inventé par l'équipe | en place |
| [D-21](#d-21) | Schéma | Format commun des signaux (API V1 + demo_v2) | Calculé à partir d'autres données | en place |
| [D-22](#d-22) | Schéma | Table thèmes de marché ↔ secteurs clients | Choix de méthode ou d'outil | en place |
| [D-23](#d-23) | Conformité | Valeurs de référence du document Product DATA V3 | Inventé par l'équipe | en place |
| [D-24](#d-24) | Données | Copie du jeu GOR V3 dans ce dépôt | Inventé par l'équipe | en place |

## D-01

**Clients, projets, opportunités et rendez-vous fictifs** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Écrits par l'équipe Data d'après la doc fonctionnelle v2 (tickets DATA-US03 à US06), générés par data/demo_v2/generer_demo_v2.py. |
| Pourquoi | L'équipe n'a pas accès aux données de Givaudan. Des données inventées évitent tout risque RGPD et toute confusion avec un vrai client. |
| Limites | Les situations sont plausibles mais simplifiées : elles ne remplacent pas un test avec de vrais commerciaux. |
| Fichiers | `data/demo_v2/clients.json`, `data/demo_v2/projects.json`, `data/demo_v2/opportunities.json`, `data/demo_v2/meetings.json`, `data/demo_v2/meeting_context.json` |
| Preuves | `data/demo_v2/README.md`, `data/tests/test_clients_v2.py` |

Écarté :

- **Vraies données CRM de Givaudan** : Pas d'accès pendant le hackathon
- **Données récupérées sur internet (scraping)** : Interdit par nos règles : licence floue, données personnelles possibles
- **Vrais noms de marques** : Fait croire à une vraie relation commerciale ; remplacés par des noms inventés

## D-02

**3 clients de démo aux profils différents** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Doc fonctionnelle v2 : C-01 stratégique en croissance, C-02 actif avec contrainte budgétaire, C-03 à développer. |
| Pourquoi | Trois profils suffisent à montrer les 6 types d'opportunité de la doc, chacun avec ses signaux. |
| Limites | Les compteurs (projets actifs, opportunités) ne sont pas stockés : ils sont calculés, pour ne jamais se contredire. |
| Fichiers | `data/demo_v2/clients.json` |
| Preuves | `data/demo_v2/README.md`, `data/tests/test_clients_v2.py` |

Écarté :

- **Un seul client** : Ne montre pas la différence de priorité entre profils
- **Beaucoup de clients dans la démo** : Démo plus longue à présenter ; le volume est couvert par D-15

## D-03

**Jeu de démo v1 (8 clients, 12 opportunités, 36 questions)** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Section 9.3 de la doc fonctionnelle, généré par data/demo/generer_demo.py. |
| Pourquoi | Première version du prototype, gardée pour la comparaison V1 / V2. |
| Limites | Remplacé par la v2 pour la démo ; ne plus l'enrichir. |
| Fichiers | `data/demo/clients.json`, `data/demo/opportunities.json`, `data/demo/questions.json`, `data/demo/best_practices.json`, `data/demo/users.json`, `data/demo/meetings.json` |
| Preuves | `data/demo/README.md` |

Écarté :

- **Supprimer la v1** : Perdrait la base de comparaison V1 / V2 demandée par le formateur

## D-04

**Données de l'API V1 (dossier ia/donnees)** · Inventé par l'équipe · statut : écart à corriger

| | |
|---|---|
| D'où | Jeu de données de Tech, copié tel quel (ia/README.md). |
| Pourquoi | Garder exactement les données de l'app de Tech, pour que l'API V1 réponde sur les mêmes clients. |
| Limites | ia/donnees/clients.json contient encore 3 vraies marques (PepsiCo, Danone, Nestlé) : à remplacer par des noms inventés, avec Tech. |
| Fichiers | `ia/donnees/clients.json`, `ia/donnees/clients-insights.json`, `ia/donnees/meetings.json`, `ia/donnees/opportunities.json`, `ia/donnees/projects.json`, `ia/donnees/questions_preparees.json`, `ia/donnees/signals.json` |
| Preuves | `ia/README.md`, `docs/TESTS_MODELES.md` |

Écarté :

- **Réécrire ces données côté Data** : Écart avec l'app de Tech

## D-05

**Tendances de marché Open Food Facts** · Source publique réelle · statut : en place

| | |
|---|---|
| D'où | Open Food Facts, export CSV, produits vendus en France ; licence ODbL 1.0 (base dérivée, même licence). |
| Pourquoi | Seule source ouverte trouvée qui donne des tendances par catégorie de produit, sans clé ni coût. |
| Limites | Base contributive (bénévoles), années Covid, échantillons parfois petits (< 50 produits : indicatif). Période affichée 2020→2022. |
| Fichiers | `data/signaux/signaux_marche.json` |
| Preuves | `data/signaux/README.md`, `data/signaux/biais_maturite.py`, `data/tests/test_signaux.py` |

Écarté :

- **Période 2023→2025** : Biais de maturité : les produits récents ont moins de tags, presque toutes les parts baissent à tort
- **Oqali (INRAE / Anses)** : Pas de licence claire trouvée
- **Tendances inventées** : C'était le cas en v1 : remplacées par des chiffres vérifiables

## D-06

**Prix du sucre importé (INSEE, IPPMP, idbank 010002028)** · Source publique réelle · statut : en place

| | |
|---|---|
| D'où | INSEE, API SDMX sans clé, Licence Ouverte 2.0, « Source : Insee ». Signal S-08. |
| Pourquoi | Coût réel d'une matière première, mis à jour chaque mois : étaye une contrainte budgétaire. |
| Limites | Prix mondial à l'import, pas le coût du client : +15 % sur un an mais environ −39 % depuis octobre 2023, les deux chiffres sont à montrer. |
| Fichiers | `data/demo_v2/signals.json` |
| Preuves | `data/sources/README_sources.md` |

Écarté :

- **Eurostat IPCH et SCB (Suède)** : Baisse due à la TVA alimentaire suédoise (12 % → 6 % au 01/04/2026), et ce sont des prix consommateurs, pas des coûts d'ingrédients

## D-07

**Liste européenne des arômes autorisés (règlement 1334/2008)** · Source publique réelle · statut : en place

| | |
|---|---|
| D'où | Commission européenne (DG SANTE), API JSON sans clé, CC BY 4.0. Signal S-11 (limonène). |
| Pourquoi | Fait réglementaire vérifiable, en lien direct avec le métier des arômes. |
| Limites | La liste dit ce qui est autorisé, pas ce qui est tendance ; elle ne couvre pas l'étiquetage. |
| Fichiers | `data/demo_v2/signals.json` |
| Preuves | `data/sources/README_sources.md` |

Écarté :

- **Liste des additifs (1333/2008)** : Licence vérifiée mais pas encore de cas d'usage dans la démo

## D-08

**Rapport intégré Givaudan 2025** · Source publique réelle · statut : en place

| | |
|---|---|
| D'où | Rapport public de Givaudan, pp. 49-50. Signal S-09 (transparence, clean label, durable). |
| Pourquoi | Ancre la démo dans les priorités publiques de Givaudan, sans donnée confidentielle. |
| Limites | Texte de communication de l'entreprise : une orientation, pas une mesure. |
| Fichiers | `data/demo_v2/signals.json` |
| Preuves | `data/demo_v2/README.md` |

Écarté :

- **Documents internes de Givaudan** : Pas d'accès, et confidentiels

## D-09

**Comptes rendus de rendez-vous fictifs (30 cas, graine 42)** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Générés par data/cas_test/generer_cas_test.py : 10 complets, 10 partiels, 5 contradictoires, 5 hors sujet ; français et anglais. |
| Pourquoi | Aucun corpus ouvert ne couvre des rendez-vous commerciaux dans l'alimentaire avec une licence réutilisable. |
| Limites | Textes plus réguliers que de vraies notes : les scores sont probablement optimistes. |
| Fichiers | `data/cas_test/sorties/interactions.csv`, `data/cas_test/sorties/verite_terrain.json` |
| Preuves | `data/cas_test/README.md`, `data/sources/README_sources.md` |

Écarté :

- **MeetingBank, DialogSum** : Licence non commerciale (CC BY-NC-SA) ; MeetingBank nomme des élus
- **AMI Meeting Corpus, QMSum** : Réunions de conception produit en anglais, pas de vente ; mis de côté
- **saas-sales-conversations** : Logiciel, pas alimentaire ; mis de côté

## D-10

**Détection des opportunités par règles, sans IA** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | 6 règles écrites en clair (DATA-US07), appliquées par data/demo_v2/detection.py. |
| Pourquoi | Chaque opportunité cite la règle et les signaux qui l'ont créée : explicable au commercial, même résultat à chaque lancement. |
| Limites | Mesuré le 01/12 sur un jeu de contrôle (12 clients, écrit avant de modifier les règles) : précision 100 %, rappel 94 %, F1 0,97. Le jeu principal (F1 1,00) a servi à régler les mots-clés : il ne prouve plus rien seul. Les deux jeux sont écrits par la même personne que les règles ; un mot-clé générique (« prix », « trop ») peut encore créer une fausse opportunité. |
| Fichiers | `data/demo_v2/regles_detection.json` |
| Preuves | `data/tests/test_detection.py`, `data/eval_detection/resultats_detection.md` |

Écarté :

- **Détection par un LLM local** : Résultat qui varie d'un lancement à l'autre, difficile à justifier, lent sur un PC sans carte graphique

## D-11

**Un signal sert une fois par famille : un besoin produit et une contrainte de budget** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Correction du 30/11/2026 (plantage), puis du 01/12/2026 : « nouvelle gamme… avec un budget serré » donne les 2 opportunités. |
| Pourquoi | Un besoin produit (R-01 à R-04, R-06) et une contrainte de budget (R-05) sont 2 informations distinctes ; deux besoins produit dans la même phrase restent à la 1re règle. Le champ opportunity_id du signal garde la 1re opportunité : le modèle de données ne change pas. |
| Limites | La 2e opportunité liste le signal dans signal_ids, mais le signal ne pointe que vers la 1re (opportunity_id) : à savoir côté Tech. |
| Fichiers | `data/demo_v2/regles_detection.json` |
| Preuves | `data/tests/test_detection.py` |

Écarté :

- **Lever une erreur** : Toute la détection plantait dès qu'une phrase touchait 2 règles
- **Rattacher un signal à plusieurs opportunités** : Change le modèle de données partagé avec Tech

## D-12

**Grille de qualification et priorité** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Ticket DATA-US09 : niveaux, définitions, origine de l'information et points par critère. |
| Pourquoi | Priorité calculée et détaillée (reasoning) au lieu d'une note donnée à la main. |
| Limites | Points fixés par l'équipe, non validés par des commerciaux de Givaudan. |
| Fichiers | `data/demo_v2/grille_qualification.json` |
| Preuves | `data/tests/test_grille_qualification.py` |

Écarté :

- **Priorité saisie à la main** : Pas justifiable devant le jury ni le commercial

## D-13

**Banque de 36 questions (12 opportunités)** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Banque tenue par l'équipe G03 ; colonne Origine : PDF du sujet, proposition d'Amir, ou nouvelle question. |
| Pourquoi | Chaque question est liée à un champ du brief : on sait quelle information elle cherche. |
| Limites | Aucune question n'est encore validée par un senior (toutes « Suggérée »). |
| Fichiers | `data/questions/questions_source.csv`, `data/questions/questions.json`, `data/questions/exemples/brief_exemple.json` |
| Preuves | `data/questions/README.md`, `data/tests/test_questions.py` |

Écarté :

- **Questions générées en direct par l'IA uniquement** : Lent sur CPU et format pas toujours respecté (docs/TESTS_MODELES.md)

## D-14

**IA en local avec Ollama, sans API externe** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Ollama sur le PC de l'équipe. |
| Pourquoi | Gratuit (contrainte du projet) et aucune donnée ne sort du poste (RGPD). |
| Limites | Lent sur un PC sans carte graphique : 30 à 100 s par réponse. |
| Preuves | `docs/INTEGRATION_TECH.md` |

Écarté :

- **API payantes (OpenAI, Anthropic…)** : Payantes, et les données sortent du poste
- **Hébergement gratuit en ligne (Hugging Face Spaces, Render)** : Trop peu de mémoire, ou payant pour Docker

## D-15

**Recherche par embeddings nomic-embed-text plutôt que TF-IDF** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Comparaison V1 / V2 du 13/11/2026. |
| Pourquoi | La bonne question est dans les 3 proposées 60 % du temps, contre 47 % en TF-IDF. |
| Limites | Mesure sur peu de cas, données fictives. |
| Preuves | `docs/COMPARAISON_V1_V2.md` |

Écarté :

- **TF-IDF seul** : Moins bon (47 %) ; gardé en repli si Ollama ne répond pas
- **bge-m3** : Mesuré plus tard sur un autre poste, voir la branche feature/data-benchmark d'example-rag

## D-16

**Génération qwen2.5:1.5b dans l'API RAG** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Dépôt Gr03-Marvels-MD4 ; évaluation du 12/11/2026 (29/30 cas). |
| Pourquoi | Petit modèle assez rapide sur CPU, qui respecte le format avec le schéma JSON imposé. |
| Limites | Le test des modèles a été fait avant le schéma JSON imposé : à refaire avec la version actuelle (benchmark E4). |
| Preuves | `docs/TESTS_MODELES.md`, `docs/evaluation.md` |

Écarté :

- **llama3.2:1b** : Format non respecté au test du 12/11
- **gemma2:2b** : Format respecté mais 69 s, questions générales
- **llama3.2:3b** : 98 s, bascule sur le plan B

## D-17

**Compte rendu par règles par défaut, qwen2.5:3b en option** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Banc DATA-US11 sur 30 comptes rendus fictifs. |
| Pourquoi | Règles : précision 1,00 et rappel 1,00 sur ces cas ; qwen2.5:3b : 0,77 et 0,87. |
| Limites | Les règles cherchent des mots-clés, elles ne comprennent pas le sens : le score parfait vient de cas réguliers. |
| Fichiers | `data/cas_test/resultats_v1_v2.json`, `data/cas_test/sorties/predictions_v1.json`, `data/cas_test/sorties/scores_v1.json` |
| Preuves | `docs/COMPARAISON_V1_V2.md`, `data/cas_test/README.md` |

Écarté :

- **LLM par défaut** : Moins précis sur les mêmes cas et plus lent

## D-18

**Plan B : questions préparées et relues** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Décision pour la démo (docs/TESTS_MODELES.md). |
| Pourquoi | Réponse immédiate si l'IA est lente ou ne répond pas ; le champ source dit « simule ». |
| Limites | Questions écrites à l'avance : moins adaptées au dernier échange. |
| Preuves | `docs/TESTS_MODELES.md`, `ia/README.md` |

Écarté :

- **Toujours attendre l'IA** : 30 à 100 s d'attente devant le jury, risque d'échec

## D-19

**Évaluation de la détection sur 4 spécialités (24 clients)** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Écrit le 30/11/2026 ; catégories reprises du rapport intégré Givaudan 2025. Seul le règlement (UE) 2023/1545 est réel. |
| Pourquoi | Au moins 3 spécialités étaient demandées : 4 permettent de comparer les 2 divisions (Boissons, Produits laitiers, Plats préparés et sauces pour Taste & Wellbeing ; Hygiène et soins pour Fragrance & Beauty). |
| Limites | Les réponses attendues ont été écrites par la même personne que l'évaluation : à faire relire, et à compléter par des clients écrits par quelqu'un d'autre. |
| Fichiers | `data/eval_detection/clients.json`, `data/eval_detection/projects.json`, `data/eval_detection/signals.json`, `data/eval_detection/attendu.json`, `data/eval_detection/resultats_detection.json` |
| Preuves | `data/eval_detection/README.md`, `data/tests/test_eval_detection.py` |

Écarté :

- **3 spécialités, toutes Taste & Wellbeing** : Ne teste pas la parfumerie, où le vocabulaire diffère (« collection », allergènes)
- **Produits sucrés, snacks, parfumerie fine** : Non retenus pour garder 6 clients par spécialité ; à ajouter si le temps le permet
- **Tester sur les seuls clients de la démo** : Les règles ont été écrites pour eux : le score serait trompeur

## D-20

**Jeu de contrôle de la détection (12 clients)** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Écrit et figé le 01/12/2026 AVANT de modifier les règles (data/eval_detection/generer_controle.py), avec d'autres phrases que le jeu principal ; mêmes 4 spécialités, 3 clients chacune. |
| Pourquoi | Les règles ont été corrigées en regardant les erreurs du jeu principal (D-19) : seul un jeu jamais utilisé pour les régler mesure le vrai progrès (F1 0,32 avant, 0,97 après). |
| Limites | Écrit par la même personne que les règles. Une correction (déjà engagé, trouvée sur E-05) corrige aussi EC-05. Un 3e jeu écrit par un autre membre reste à faire. |
| Fichiers | `data/eval_detection/controle/clients.json`, `data/eval_detection/controle/projects.json`, `data/eval_detection/controle/signals.json`, `data/eval_detection/controle/attendu.json`, `data/eval_detection/controle/resultats_detection.json` |
| Preuves | `data/eval_detection/README.md`, `data/tests/test_eval_detection.py` |

Écarté :

- **Ne garder que le jeu principal** : Son score monte mécaniquement quand on ajoute ses propres phrases aux règles
- **Couper le jeu principal en deux** : 12 clients pour régler, c'est trop peu ; et ses phrases avaient déjà été lues

## D-21

**Format commun des signaux (API V1 + demo_v2)** · Calculé à partir d'autres données · statut : en place

| | |
|---|---|
| D'où | Calculé par data/schema/normaliser_signaux.py à partir de ia/donnees/signals.json (18 signaux) et data/demo_v2/signals.json (11 signaux), avec la table de correspondance vocabulaire_signaux.json. |
| Pourquoi | Les deux fichiers décrivent la même chose avec des valeurs différentes (français / anglais, avec ou sans client). Un format commun est nécessaire avant d'ajouter des sources externes, sinon chaque nouvelle source crée un 3e format. |
| Limites | Codes en anglais (ceux de la détection), libellés français conservés. Le client des signaux de l'API V1 est déduit de leur opportunité. Le type « projet » de l'API V1 n'a pas d'équivalent dans demo_v2 (code project_followup). |
| Fichiers | `data/schema/signal.schema.json`, `data/schema/vocabulaire_signaux.json`, `data/schema/signaux_unifies.json` |
| Preuves | `data/schema/normaliser_signaux.py`, `data/tests/test_schema_signaux.py` |

Écarté :

- **Réécrire les deux fichiers d'origine dans un seul format** : Casse l'API de Kevin (ia/main.py lit les valeurs françaises) et la détection (règles écrites en anglais)
- **Garder deux formats séparés** : Chaque nouveau traitement devrait gérer les deux ; les signaux de l'API V1 n'ont pas de client

## D-22

**Table thèmes de marché ↔ secteurs clients** · Choix de méthode ou d'outil · statut : en place

| | |
|---|---|
| D'où | Écrite par l'équipe Data le 01/12/2026 à partir des 5 signaux de marché de demo_v2 et des 11 secteurs de ia/donnees/clients.json. |
| Pourquoi | Un signal externe (article, tendance, prix) parle d'un thème, pas d'un client. Sans cette table, il ne peut être relié à aucun client et ne sert pas au copilote. |
| Limites | Liens thème → secteur choisis par l'équipe, à faire valider par un commercial. Reconnaissance par mots-clés : simple et explicable, mais rate les formulations non prévues. Deux thèmes (réduction du sucre, parfums et cosmétique) n'ont encore aucun signal : c'est la cible de l'enrichissement. |
| Fichiers | `data/referentiels/themes_secteurs.json` |
| Preuves | `data/referentiels/themes.py`, `data/tests/test_schema_signaux.py` |

Écarté :

- **Relier chaque signal externe à un client à la main** : Impossible à tenir dès qu'on collecte des dizaines d'articles
- **Demander à un modèle d'IA de deviner le client** : Pas vérifiable, et risque d'inventer un lien

## D-23

**Valeurs de référence du document Product DATA V3** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Recopiées le 02/12/2026 du document Product « GOR — Réponses DATA et décisions de cadrage » (DATA V3) : fiches des 10 comptes, projets et signaux (§1.3), contacts (§7.3) et exemple de projet (§8), soit 297 valeurs. |
| Pourquoi | Le contrôle data/gor/controle_data_v3.py compare les données GOR V3 à ces valeurs, sans lire le PDF ni le code qui les produit : il vérifie que les données de démo disent bien ce que le Product a écrit. |
| Limites | Valeurs fictives, comme tout le document DATA V3. Si le Product change le document, il faut recopier les valeurs. « URL fictive dans l'environnement de démonstration » est lu comme : une URL fictive est attendue. |
| Fichiers | `data/gor/valeurs_data_v3.json` |
| Preuves | `data/gor/controle_data_v3.py`, `data/tests/test_controle_data_v3.py` |

Écarté :

- **Lire le PDF à chaque contrôle** : Il faut un outil d'extraction PDF sur chaque poste, et la mise en page du PDF coupe certaines lignes
- **Comparer aux fichiers GOR eux-mêmes** : Le contrôle ne serait plus indépendant : il validerait les données avec elles-mêmes

## D-24

**Copie du jeu GOR V3 dans ce dépôt** · Inventé par l'équipe · statut : en place

| | |
|---|---|
| D'où | Copie sans modification, le 02/12/2026, des 14 fichiers JSON de app-hackathon/web/data/gor : le jeu GOR V3 de l'équipe Data, construit d'après le document Product DATA V3 et les 20 fiches existantes de l'app. |
| Pourquoi | Le jeu n'est pas encore poussé dans app-hackathon : sans cette copie, un correcteur qui clone seulement Data_intelligence ne peut ni lancer les routes /gor/v1 ni le contrôle DATA V3. Les deux cherchent d'abord GOR_DATA_DIR, puis app-hackathon à côté du dépôt, puis cette copie. |
| Limites | Copie figée : elle peut prendre du retard sur le jeu d'app-hackathon. Il faut la recopier quand le jeu change, puis relancer le contrôle et les tests. Données simulées (is_simulated = true dans les 12 fichiers de données). |
| Fichiers | `data/gor/donnees_v3/accounts.json`, `data/gor/donnees_v3/clients.json`, `data/gor/donnees_v3/contacts.json`, `data/gor/donnees_v3/evidence.json`, `data/gor/donnees_v3/export_app.json`, `data/gor/donnees_v3/opportunities.json`, `data/gor/donnees_v3/opportunity_accounts.json`, `data/gor/donnees_v3/opportunity_evidence.json`, `data/gor/donnees_v3/preparations.json`, `data/gor/donnees_v3/project_relations.json`, `data/gor/donnees_v3/projects.json`, `data/gor/donnees_v3/prospects.json`, `data/gor/donnees_v3/signals.json`, `data/gor/donnees_v3/tests_p0.json` |
| Preuves | `data/gor/donnees_v3/LISEZMOI.md`, `data/api/gor_v1.py`, `data/gor/controle_data_v3.py` |

Écarté :

- **Lire seulement app-hackathon/web/data/gor** : Le jeu n'existe que dans une branche locale : rien ne marche sur une autre machine
- **Modifier la copie pour corriger les écarts (URL des signaux)** : La copie ne serait plus le jeu de l'équipe, et le contrôle ne mesurerait plus le vrai jeu
