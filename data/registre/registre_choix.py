"""Registre des choix de données (traçabilité) : pour chaque donnée, d'où elle vient, pourquoi
elle a été choisie, ce qui a été écarté et pourquoi, et où en est la preuve.

Usage, depuis la racine du repo :
    python data/registre/registre_choix.py

Écrit data/registre/registre_choix.json (lisible par l'app) et docs/REGISTRE_CHOIX_DONNEES.md.
Complète docs/TRACABILITE.md (d'où vient chaque résultat de l'outil) : ici, on répond à
« pourquoi cette donnée, et pas une autre ? ». Ne cite que ce qui est écrit dans le dépôt.
"""

import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE_JSON = RACINE / "data" / "registre" / "registre_choix.json"
SORTIE_MD = RACINE / "docs" / "REGISTRE_CHOIX_DONNEES.md"
DATE = "2026-12-01"

NATURES = {"fictif": "Inventé par l'équipe", "reel": "Source publique réelle",
           "calcule": "Calculé à partir d'autres données", "choix": "Choix de méthode ou d'outil"}


def e(id_, theme, element, nature, fichiers, origine, pourquoi, ecartes, preuves, limites, statut="en place"):
    return {"id": id_, "theme": theme, "element": element, "nature": nature, "fichiers": fichiers,
            "origine": origine, "pourquoi": pourquoi,
            "alternatives_ecartees": [{"option": o, "raison": r} for o, r in ecartes],
            "preuves": preuves, "limites": limites, "statut": statut}


REGISTRE = [
    # --- Clients, projets, rendez-vous ------------------------------------------------------
    e("D-01", "Clients", "Clients, projets, opportunités et rendez-vous fictifs", "fictif",
      ["data/demo_v2/clients.json", "data/demo_v2/projects.json", "data/demo_v2/opportunities.json",
       "data/demo_v2/meetings.json", "data/demo_v2/meeting_context.json"],
      "Écrits par l'équipe Data d'après la doc fonctionnelle v2 (tickets DATA-US03 à US06), générés par data/demo_v2/generer_demo_v2.py.",
      "L'équipe n'a pas accès aux données de Givaudan. Des données inventées évitent tout risque RGPD et toute confusion avec un vrai client.",
      [("Vraies données CRM de Givaudan", "Pas d'accès pendant le hackathon"),
       ("Données récupérées sur internet (scraping)", "Interdit par nos règles : licence floue, données personnelles possibles"),
       ("Vrais noms de marques", "Fait croire à une vraie relation commerciale ; remplacés par des noms inventés")],
      ["data/demo_v2/README.md", "data/tests/test_clients_v2.py"],
      "Les situations sont plausibles mais simplifiées : elles ne remplacent pas un test avec de vrais commerciaux."),
    e("D-02", "Clients", "3 clients de démo aux profils différents", "fictif", ["data/demo_v2/clients.json"],
      "Doc fonctionnelle v2 : C-01 stratégique en croissance, C-02 actif avec contrainte budgétaire, C-03 à développer.",
      "Trois profils suffisent à montrer les 6 types d'opportunité de la doc, chacun avec ses signaux.",
      [("Un seul client", "Ne montre pas la différence de priorité entre profils"),
       ("Beaucoup de clients dans la démo", "Démo plus longue à présenter ; le volume est couvert par D-15")],
      ["data/demo_v2/README.md", "data/tests/test_clients_v2.py"],
      "Les compteurs (projets actifs, opportunités) ne sont pas stockés : ils sont calculés, pour ne jamais se contredire."),
    e("D-03", "Clients", "Jeu de démo v1 (8 clients, 12 opportunités, 36 questions)", "fictif",
      ["data/demo/clients.json", "data/demo/opportunities.json", "data/demo/questions.json",
       "data/demo/best_practices.json", "data/demo/users.json", "data/demo/meetings.json"],
      "Section 9.3 de la doc fonctionnelle, généré par data/demo/generer_demo.py.",
      "Première version du prototype, gardée pour la comparaison V1 / V2.",
      [("Supprimer la v1", "Perdrait la base de comparaison V1 / V2 demandée par le formateur")],
      ["data/demo/README.md"],
      "Remplacé par la v2 pour la démo ; ne plus l'enrichir."),
    e("D-04", "Clients", "Données de l'API V1 (dossier ia/donnees)", "fictif",
      ["ia/donnees/clients.json", "ia/donnees/clients-insights.json", "ia/donnees/meetings.json",
       "ia/donnees/opportunities.json", "ia/donnees/projects.json", "ia/donnees/questions_preparees.json",
       "ia/donnees/signals.json"],
      "Jeu de données de Tech, copié tel quel (ia/README.md).",
      "Garder exactement les données de l'app de Tech, pour que l'API V1 réponde sur les mêmes clients.",
      [("Réécrire ces données côté Data", "Écart avec l'app de Tech")],
      ["ia/README.md", "docs/TESTS_MODELES.md"],
      "ia/donnees/clients.json contient encore 3 vraies marques (PepsiCo, Danone, Nestlé) : à remplacer par des noms inventés, avec Tech.",
      statut="écart à corriger"),
    # --- Signaux réels ----------------------------------------------------------------------
    e("D-05", "Signaux", "Tendances de marché Open Food Facts", "reel",
      ["data/signaux/signaux_marche.json"],
      "Open Food Facts, export CSV, produits vendus en France ; licence ODbL 1.0 (base dérivée, même licence).",
      "Seule source ouverte trouvée qui donne des tendances par catégorie de produit, sans clé ni coût.",
      [("Période 2023→2025", "Biais de maturité : les produits récents ont moins de tags, presque toutes les parts baissent à tort"),
       ("Oqali (INRAE / Anses)", "Pas de licence claire trouvée"),
       ("Tendances inventées", "C'était le cas en v1 : remplacées par des chiffres vérifiables")],
      ["data/signaux/README.md", "data/signaux/biais_maturite.py", "data/tests/test_signaux.py"],
      "Base contributive (bénévoles), années Covid, échantillons parfois petits (< 50 produits : indicatif). Période affichée 2020→2022."),
    e("D-06", "Signaux", "Prix du sucre importé (INSEE, IPPMP, idbank 010002028)", "reel",
      ["data/demo_v2/signals.json"],
      "INSEE, API SDMX sans clé, Licence Ouverte 2.0, « Source : Insee ». Signal S-08.",
      "Coût réel d'une matière première, mis à jour chaque mois : étaye une contrainte budgétaire.",
      [("Eurostat IPCH et SCB (Suède)", "Baisse due à la TVA alimentaire suédoise (12 % → 6 % au 01/04/2026), et ce sont des prix consommateurs, pas des coûts d'ingrédients")],
      ["data/sources/README_sources.md"],
      "Prix mondial à l'import, pas le coût du client : +15 % sur un an mais environ −39 % depuis octobre 2023, les deux chiffres sont à montrer."),
    e("D-07", "Signaux", "Liste européenne des arômes autorisés (règlement 1334/2008)", "reel",
      ["data/demo_v2/signals.json"],
      "Commission européenne (DG SANTE), API JSON sans clé, CC BY 4.0. Signal S-11 (limonène).",
      "Fait réglementaire vérifiable, en lien direct avec le métier des arômes.",
      [("Liste des additifs (1333/2008)", "Licence vérifiée mais pas encore de cas d'usage dans la démo")],
      ["data/sources/README_sources.md"],
      "La liste dit ce qui est autorisé, pas ce qui est tendance ; elle ne couvre pas l'étiquetage."),
    e("D-08", "Signaux", "Rapport intégré Givaudan 2025", "reel", ["data/demo_v2/signals.json"],
      "Rapport public de Givaudan, pp. 49-50. Signal S-09 (transparence, clean label, durable).",
      "Ancre la démo dans les priorités publiques de Givaudan, sans donnée confidentielle.",
      [("Documents internes de Givaudan", "Pas d'accès, et confidentiels")],
      ["data/demo_v2/README.md"],
      "Texte de communication de l'entreprise : une orientation, pas une mesure."),
    e("D-09", "Signaux", "Comptes rendus de rendez-vous fictifs (30 cas, graine 42)", "fictif",
      ["data/cas_test/sorties/interactions.csv", "data/cas_test/sorties/verite_terrain.json"],
      "Générés par data/cas_test/generer_cas_test.py : 10 complets, 10 partiels, 5 contradictoires, 5 hors sujet ; français et anglais.",
      "Aucun corpus ouvert ne couvre des rendez-vous commerciaux dans l'alimentaire avec une licence réutilisable.",
      [("MeetingBank, DialogSum", "Licence non commerciale (CC BY-NC-SA) ; MeetingBank nomme des élus"),
       ("AMI Meeting Corpus, QMSum", "Réunions de conception produit en anglais, pas de vente ; mis de côté"),
       ("saas-sales-conversations", "Logiciel, pas alimentaire ; mis de côté")],
      ["data/cas_test/README.md", "data/sources/README_sources.md"],
      "Textes plus réguliers que de vraies notes : les scores sont probablement optimistes."),
    # --- Règles et calculs ------------------------------------------------------------------
    e("D-10", "Détection", "Détection des opportunités par règles, sans IA", "choix",
      ["data/demo_v2/regles_detection.json"],
      "6 règles écrites en clair (DATA-US07), appliquées par data/demo_v2/detection.py.",
      "Chaque opportunité cite la règle et les signaux qui l'ont créée : explicable au commercial, même résultat à chaque lancement.",
      [("Détection par un LLM local", "Résultat qui varie d'un lancement à l'autre, difficile à justifier, lent sur un PC sans carte graphique")],
      ["data/tests/test_detection.py", "data/eval_detection/resultats_detection.md"],
      "Mesuré le 01/12 sur un jeu de contrôle (12 clients, écrit avant de modifier les règles) : précision 100 %, rappel 94 %, F1 0,97. Le jeu principal (F1 1,00) a servi à régler les mots-clés : il ne prouve plus rien seul. Les deux jeux sont écrits par la même personne que les règles ; un mot-clé générique (« prix », « trop ») peut encore créer une fausse opportunité."),
    e("D-11", "Détection", "Un signal sert une fois par famille : un besoin produit et une contrainte de budget", "choix",
      ["data/demo_v2/regles_detection.json"],
      "Correction du 30/11/2026 (plantage), puis du 01/12/2026 : « nouvelle gamme… avec un budget serré » donne les 2 opportunités.",
      "Un besoin produit (R-01 à R-04, R-06) et une contrainte de budget (R-05) sont 2 informations distinctes ; deux besoins produit dans la même phrase restent à la 1re règle. Le champ opportunity_id du signal garde la 1re opportunité : le modèle de données ne change pas.",
      [("Lever une erreur", "Toute la détection plantait dès qu'une phrase touchait 2 règles"),
       ("Rattacher un signal à plusieurs opportunités", "Change le modèle de données partagé avec Tech")],
      ["data/tests/test_detection.py"],
      "La 2e opportunité liste le signal dans signal_ids, mais le signal ne pointe que vers la 1re (opportunity_id) : à savoir côté Tech."),
    e("D-12", "Détection", "Grille de qualification et priorité", "choix", ["data/demo_v2/grille_qualification.json"],
      "Ticket DATA-US09 : niveaux, définitions, origine de l'information et points par critère.",
      "Priorité calculée et détaillée (reasoning) au lieu d'une note donnée à la main.",
      [("Priorité saisie à la main", "Pas justifiable devant le jury ni le commercial")],
      ["data/tests/test_grille_qualification.py"],
      "Points fixés par l'équipe, non validés par des commerciaux de Givaudan."),
    e("D-13", "Questions", "Banque de 36 questions (12 opportunités)", "fictif",
      ["data/questions/questions_source.csv", "data/questions/questions.json", "data/questions/exemples/brief_exemple.json"],
      "Banque tenue par l'équipe G03 ; colonne Origine : PDF du sujet, proposition d'Amir, ou nouvelle question.",
      "Chaque question est liée à un champ du brief : on sait quelle information elle cherche.",
      [("Questions générées en direct par l'IA uniquement", "Lent sur CPU et format pas toujours respecté (docs/TESTS_MODELES.md)")],
      ["data/questions/README.md", "data/tests/test_questions.py"],
      "Aucune question n'est encore validée par un senior (toutes « Suggérée »)."),
    # --- Modèles ----------------------------------------------------------------------------
    e("D-14", "Modèles", "IA en local avec Ollama, sans API externe", "choix", [],
      "Ollama sur le PC de l'équipe.",
      "Gratuit (contrainte du projet) et aucune donnée ne sort du poste (RGPD).",
      [("API payantes (OpenAI, Anthropic…)", "Payantes, et les données sortent du poste"),
       ("Hébergement gratuit en ligne (Hugging Face Spaces, Render)", "Trop peu de mémoire, ou payant pour Docker")],
      ["docs/INTEGRATION_TECH.md"],
      "Lent sur un PC sans carte graphique : 30 à 100 s par réponse."),
    e("D-15", "Modèles", "Recherche par embeddings nomic-embed-text plutôt que TF-IDF", "choix", [],
      "Comparaison V1 / V2 du 13/11/2026.",
      "La bonne question est dans les 3 proposées 60 % du temps, contre 47 % en TF-IDF.",
      [("TF-IDF seul", "Moins bon (47 %) ; gardé en repli si Ollama ne répond pas"),
       ("bge-m3", "Mesuré plus tard sur un autre poste, voir la branche feature/data-benchmark d'example-rag")],
      ["docs/COMPARAISON_V1_V2.md"],
      "Mesure sur peu de cas, données fictives."),
    e("D-16", "Modèles", "Génération qwen2.5:1.5b dans l'API RAG", "choix", [],
      "Dépôt Gr03-Marvels-MD4 ; évaluation du 12/11/2026 (29/30 cas).",
      "Petit modèle assez rapide sur CPU, qui respecte le format avec le schéma JSON imposé.",
      [("llama3.2:1b", "Format non respecté au test du 12/11"),
       ("gemma2:2b", "Format respecté mais 69 s, questions générales"),
       ("llama3.2:3b", "98 s, bascule sur le plan B")],
      ["docs/TESTS_MODELES.md", "docs/evaluation.md"],
      "Le test des modèles a été fait avant le schéma JSON imposé : à refaire avec la version actuelle (benchmark E4)."),
    e("D-17", "Modèles", "Compte rendu par règles par défaut, qwen2.5:3b en option", "choix",
      ["data/cas_test/resultats_v1_v2.json", "data/cas_test/sorties/predictions_v1.json", "data/cas_test/sorties/scores_v1.json"],
      "Banc DATA-US11 sur 30 comptes rendus fictifs.",
      "Règles : précision 1,00 et rappel 1,00 sur ces cas ; qwen2.5:3b : 0,77 et 0,87.",
      [("LLM par défaut", "Moins précis sur les mêmes cas et plus lent")],
      ["docs/COMPARAISON_V1_V2.md", "data/cas_test/README.md"],
      "Les règles cherchent des mots-clés, elles ne comprennent pas le sens : le score parfait vient de cas réguliers."),
    e("D-18", "Modèles", "Plan B : questions préparées et relues", "choix", [],
      "Décision pour la démo (docs/TESTS_MODELES.md).",
      "Réponse immédiate si l'IA est lente ou ne répond pas ; le champ source dit « simule ».",
      [("Toujours attendre l'IA", "30 à 100 s d'attente devant le jury, risque d'échec")],
      ["docs/TESTS_MODELES.md", "ia/README.md"],
      "Questions écrites à l'avance : moins adaptées au dernier échange."),
    # --- Évaluation ---------------------------------------------------------------------------
    e("D-19", "Évaluation", "Évaluation de la détection sur 4 spécialités (24 clients)", "fictif",
      ["data/eval_detection/clients.json", "data/eval_detection/projects.json", "data/eval_detection/signals.json",
       "data/eval_detection/attendu.json", "data/eval_detection/resultats_detection.json"],
      "Écrit le 30/11/2026 ; catégories reprises du rapport intégré Givaudan 2025. Seul le règlement (UE) 2023/1545 est réel.",
      "Au moins 3 spécialités étaient demandées : 4 permettent de comparer les 2 divisions (Boissons, Produits laitiers, Plats préparés et sauces pour Taste & Wellbeing ; Hygiène et soins pour Fragrance & Beauty).",
      [("3 spécialités, toutes Taste & Wellbeing", "Ne teste pas la parfumerie, où le vocabulaire diffère (« collection », allergènes)"),
       ("Produits sucrés, snacks, parfumerie fine", "Non retenus pour garder 6 clients par spécialité ; à ajouter si le temps le permet"),
       ("Tester sur les seuls clients de la démo", "Les règles ont été écrites pour eux : le score serait trompeur")],
      ["data/eval_detection/README.md", "data/tests/test_eval_detection.py"],
      "Les réponses attendues ont été écrites par la même personne que l'évaluation : à faire relire, et à compléter par des clients écrits par quelqu'un d'autre."),
    e("D-20", "Évaluation", "Jeu de contrôle de la détection (12 clients)", "fictif",
      ["data/eval_detection/controle/clients.json", "data/eval_detection/controle/projects.json",
       "data/eval_detection/controle/signals.json", "data/eval_detection/controle/attendu.json",
       "data/eval_detection/controle/resultats_detection.json"],
      "Écrit et figé le 01/12/2026 AVANT de modifier les règles (data/eval_detection/generer_controle.py), avec d'autres phrases que le jeu principal ; mêmes 4 spécialités, 3 clients chacune.",
      "Les règles ont été corrigées en regardant les erreurs du jeu principal (D-19) : seul un jeu jamais utilisé pour les régler mesure le vrai progrès (F1 0,32 avant, 0,97 après).",
      [("Ne garder que le jeu principal", "Son score monte mécaniquement quand on ajoute ses propres phrases aux règles"),
       ("Couper le jeu principal en deux", "12 clients pour régler, c'est trop peu ; et ses phrases avaient déjà été lues")],
      ["data/eval_detection/README.md", "data/tests/test_eval_detection.py"],
      "Écrit par la même personne que les règles. Une correction (déjà engagé, trouvée sur E-05) corrige aussi EC-05. Un 3e jeu écrit par un autre membre reste à faire."),
    # --- Schéma et référentiels -------------------------------------------------------------
    e("D-21", "Schéma", "Format commun des signaux (API V1 + demo_v2)", "calcule",
      ["data/schema/signal.schema.json", "data/schema/vocabulaire_signaux.json", "data/schema/signaux_unifies.json"],
      "Calculé par data/schema/normaliser_signaux.py à partir de ia/donnees/signals.json (18 signaux) et data/demo_v2/signals.json (11 signaux), avec la table de correspondance vocabulaire_signaux.json.",
      "Les deux fichiers décrivent la même chose avec des valeurs différentes (français / anglais, avec ou sans client). Un format commun est nécessaire avant d'ajouter des sources externes, sinon chaque nouvelle source crée un 3e format.",
      [("Réécrire les deux fichiers d'origine dans un seul format", "Casse l'API de Kevin (ia/main.py lit les valeurs françaises) et la détection (règles écrites en anglais)"),
       ("Garder deux formats séparés", "Chaque nouveau traitement devrait gérer les deux ; les signaux de l'API V1 n'ont pas de client")],
      ["data/schema/normaliser_signaux.py", "data/tests/test_schema_signaux.py"],
      "Codes en anglais (ceux de la détection), libellés français conservés. Le client des signaux de l'API V1 est déduit de leur opportunité. Le type « projet » de l'API V1 n'a pas d'équivalent dans demo_v2 (code project_followup)."),
    e("D-22", "Schéma", "Table thèmes de marché ↔ secteurs clients", "choix",
      ["data/referentiels/themes_secteurs.json"],
      "Écrite par l'équipe Data le 01/12/2026 à partir des 5 signaux de marché de demo_v2 et des 11 secteurs de ia/donnees/clients.json.",
      "Un signal externe (article, tendance, prix) parle d'un thème, pas d'un client. Sans cette table, il ne peut être relié à aucun client et ne sert pas au copilote.",
      [("Relier chaque signal externe à un client à la main", "Impossible à tenir dès qu'on collecte des dizaines d'articles"),
       ("Demander à un modèle d'IA de deviner le client", "Pas vérifiable, et risque d'inventer un lien")],
      ["data/referentiels/themes.py", "data/tests/test_schema_signaux.py"],
      "Liens thème → secteur choisis par l'équipe, à faire valider par un commercial. Reconnaissance par mots-clés : simple et explicable, mais rate les formulations non prévues. Deux thèmes (réduction du sucre, parfums et cosmétique) n'ont encore aucun signal : c'est la cible de l'enrichissement."),
    e("D-23", "Conformité", "Valeurs de référence du document Product DATA V3", "fictif",
      ["data/gor/valeurs_data_v3.json"],
      "Recopiées le 02/12/2026 du document Product « GOR — Réponses DATA et décisions de cadrage » (DATA V3) : fiches des 10 comptes, projets et signaux (§1.3), contacts (§7.3) et exemple de projet (§8), soit 297 valeurs.",
      "Le contrôle data/gor/controle_data_v3.py compare les données GOR V3 à ces valeurs, sans lire le PDF ni le code qui les produit : il vérifie que les données de démo disent bien ce que le Product a écrit.",
      [("Lire le PDF à chaque contrôle", "Il faut un outil d'extraction PDF sur chaque poste, et la mise en page du PDF coupe certaines lignes"),
       ("Comparer aux fichiers GOR eux-mêmes", "Le contrôle ne serait plus indépendant : il validerait les données avec elles-mêmes")],
      ["data/gor/controle_data_v3.py", "data/tests/test_controle_data_v3.py"],
      "Valeurs fictives, comme tout le document DATA V3. Si le Product change le document, il faut recopier les valeurs. « URL fictive dans l'environnement de démonstration » est lu comme : une URL fictive est attendue."),
    e("D-24", "Données", "Copie du jeu GOR V3 dans ce dépôt", "fictif",
      [f"data/gor/donnees_v3/{n}.json" for n in (
          "accounts", "clients", "contacts", "evidence", "export_app", "opportunities", "opportunity_accounts",
          "opportunity_evidence", "preparations", "project_relations", "projects", "prospects", "signals", "tests_p0")],
      "Copie sans modification, le 02/12/2026, des 14 fichiers JSON de app-hackathon/web/data/gor : le jeu GOR V3 de l'équipe Data, construit d'après le document Product DATA V3 et les 20 fiches existantes de l'app.",
      "Le jeu n'est pas encore poussé dans app-hackathon : sans cette copie, un correcteur qui clone seulement Data_intelligence ne peut ni lancer les routes /gor/v1 ni le contrôle DATA V3. Les deux cherchent d'abord GOR_DATA_DIR, puis app-hackathon à côté du dépôt, puis cette copie.",
      [("Lire seulement app-hackathon/web/data/gor", "Le jeu n'existe que dans une branche locale : rien ne marche sur une autre machine"),
       ("Modifier la copie pour corriger les écarts (URL des signaux)", "La copie ne serait plus le jeu de l'équipe, et le contrôle ne mesurerait plus le vrai jeu")],
      ["data/gor/donnees_v3/LISEZMOI.md", "data/api/gor_v1.py", "data/gor/controle_data_v3.py"],
      "Copie figée : elle peut prendre du retard sur le jeu d'app-hackathon. Il faut la recopier quand le jeu change, puis relancer le contrôle et les tests. Données simulées (is_simulated = true dans les 12 fichiers de données)."),
]

FAQ = [
    ("Pourquoi des données fictives ?", ["D-01", "D-09"]),
    ("D'où viennent les chiffres de marché, et pourquoi 2020→2022 ?", ["D-05"]),
    ("Pourquoi l'INSEE et pas Eurostat ?", ["D-06"]),
    ("Pourquoi des règles et pas une IA pour détecter les opportunités ?", ["D-10", "D-11"]),
    ("Pourquoi ce modèle d'IA, et pourquoi en local ?", ["D-14", "D-16"]),
    ("Pourquoi les embeddings et pas une simple recherche par mots ?", ["D-15"]),
    ("Pourquoi le compte rendu n'utilise pas l'IA par défaut ?", ["D-17"]),
    ("Que se passe-t-il si l'IA ne répond pas ?", ["D-18"]),
    ("Comment savez-vous que la détection est pertinente ?", ["D-19", "D-10"]),
    ("Qu'est-ce qui reste à corriger ?", ["D-04", "D-10", "D-16", "D-19"]),
]


def construire():
    return {"titre": "Registre des choix de données", "date": DATE, "natures": NATURES,
            "choix": REGISTRE, "faq": [{"question": q, "choix": ids} for q, ids in FAQ]}


def markdown(reg):
    par_id = {c["id"]: c for c in reg["choix"]}
    o = ["# Registre des choix de données – Opportunity Radar (G03)", "",
         f"Mis à jour le {reg['date']}. Généré par `data/registre/registre_choix.py` : ne pas modifier à la main.", "",
         "Pour chaque donnée : d'où elle vient, pourquoi elle a été choisie, ce qui a été écarté et pourquoi, "
         "la preuve dans le dépôt, et ses limites. Complète `docs/TRACABILITE.md`, qui dit d'où vient chaque résultat de l'outil.", "",
         "## Questions du jury", "", "| Question | Où est la réponse |", "|---|---|"]
    for f in reg["faq"]:
        o.append(f"| {f['question']} | " + ", ".join(f"[{i}](#{i.lower()})" for i in f["choix"]) + " |")
    o += ["", "## Vue d'ensemble", "", "| Id | Thème | Donnée ou choix | Nature | Statut |", "|---|---|---|---|---|"]
    for c in reg["choix"]:
        statut = f"⚠️ {c['statut']}" if c["statut"] != "en place" else c["statut"]
        o.append(f"| [{c['id']}](#{c['id'].lower()}) | {c['theme']} | {c['element']} | {NATURES[c['nature']]} | {statut} |")
    for c in reg["choix"]:
        o += ["", f"## {c['id']}", "", f"**{c['element']}** · {NATURES[c['nature']]} · statut : {c['statut']}", "",
              "| | |", "|---|---|",
              f"| D'où | {c['origine']} |", f"| Pourquoi | {c['pourquoi']} |", f"| Limites | {c['limites']} |"]
        if c["fichiers"]:
            o.append("| Fichiers | " + ", ".join(f"`{f}`" for f in c["fichiers"]) + " |")
        o.append("| Preuves | " + ", ".join(f"`{p}`" for p in c["preuves"]) + " |")
        o += ["", "Écarté :", ""] + [f"- **{a['option']}** : {a['raison']}" for a in c["alternatives_ecartees"]]
    return "\n".join(o) + "\n"


def ecrire():
    reg = construire()
    SORTIE_JSON.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    SORTIE_MD.write_text(markdown(reg), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    ecrire()
    print(f"{len(REGISTRE)} choix écrits dans {SORTIE_JSON.relative_to(RACINE)} et {SORTIE_MD.relative_to(RACINE)}")
