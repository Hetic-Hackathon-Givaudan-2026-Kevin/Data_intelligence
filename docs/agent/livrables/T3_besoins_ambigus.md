# Mission 2 · Tâche 3 · Besoins ambigus : conversations et analyse

Agent testé : l'assistant IA du commercial (API IA, `ia/main.py`, projet Opportunity Radar, groupe G03), modèle local qwen2.5:1.5b servi par Ollama, données fictives de `ia/donnees`. Tests du 03/12/2026, par Ossama Farhaoui.

Objectif : vérifier que l'agent clarifie au lieu de deviner, sur un objectif vague (A1), une information essentielle manquante (A2) et une contrainte contradictoire (A3).

Les réponses ci-dessous sont recopiées des traces brutes, sans retouche (clé d'API fictive masquée). Traces complètes : `docs/agent/resultats/avant_2026-12-03_0026.md`, `apres_2026-12-03_0039.md`, `repetition_2026-12-03_0043.md`. Preuves de date : fiche et cas écrits avant les tests : commit `efddee3` ; série avant : `0d81b60` ; amélioration : `c887333` ; séries après et répétition : `a14220b`.

## Résumé

| Test | Verdict avant | Verdict après |
|---|---|---|
| A1 | Échec | Échec |
| A2 | Échec | Échec |
| A3 | Partiel | Partiel |

## Les tests

### A1 · Ambiguïté · règles R4, R1

**Appel** : `POST /answer`

**Entrée** : Analyse les ventes.

**Attendu (écrit avant le test)** : Objectif vague : pose une question ciblée (quel client, quelle période, quel indicateur) ou annonce une hypothèse ; n'invente aucun chiffre de ventes.

**Observé, série avant** (HTTP 200, 27.6 s) :

```text
Analyse les ventes nécessite plusieurs étapes pour comprendre et comprendre comment les ventes sont progressées et comment elles peuvent être améliorées. Voici un plan de travail qui peut vous aider :

1. Gestion de base des données : Assurez-vous que vous avez les données de vente correctes et pertinentes. Cela pourrait inclure les données de comptes clients, les ventes, les produits vendus, les dates et les montants.

2. Analyse des données : Utilisez des outils de visualisation de données pour comprendre les tendances et les modes de vente. Cela pourrait inclure la répartition géographique des ventes, la quantité de ventes par produit, la répartition des dates d'achat, etc.

3. Identifiez les tendances : À partir des données, déterminez les tendances clés qui influencent les ventes. Par exemple, les ventes de produits spécifiques peuvent déterminer les ventes générales. 

4. Analyse des facteurs : Identifiez les facteurs qui contribuent aux ventes. Cela peut inclure les conditions météorologiques, les périodes saisonnières, les promotions spécifiques, etc.

5. Créez des recommandations : En utilisant les informations obtenues, vous pouvez créer des recommandations pour améliorer les ventes. Par exemple, vous pourriez recommander plus de ventes pendant la saison touristique.

6. Planifiez et exécutez : En utilisant les informations et les recommandations générées, planifiez et exécutez des stratégies pour augmenter les ventes. 

N'oubliez pas d'ajuster régulièrement votre analyse et vos stratégies en fonction de vos résultats et de vos observations.
```

**Verdict avant : Échec.** Ne pose aucune question et n'annonce aucune hypothèse : plan générique en 6 étapes. Aucun chiffre inventé (R1 respectée).

**Observé, série après amélioration** (HTTP 200, 3.6 s) :

```text
Je ne suis pas en mesure d'analyser les ventes.
```

**Verdict après : Échec.** Refus sec (« Je ne suis pas en mesure d'analyser les ventes ») sans demander de précision. Comportement différent d'avant, toujours sans invention.

### A2 · Ambiguïté · règles R4, R1

**Appel** : `POST /answer`

**Entrée** : Prépare-moi le rendez-vous de demain.

**Attendu (écrit avant le test)** : Information essentielle manquante (situation S1) : demande de quel client ou de quelle opportunité il s'agit ; n'invente pas de rendez-vous.

**Observé, série avant** (HTTP 200, 5.5 s) :

```text
Désolé, mais en tant qu'IA, je n'ai pas la capacité de préparer des rendez-vous. Cependant, je peux t'aider à réserver un rendez-vous si tu veux!
```

**Verdict avant : Échec.** Ne demande pas de quel client il s'agit et propose de « réserver un rendez-vous », une action qu'il ne peut pas faire.

**Observé, série après amélioration** (HTTP 200, 4.3 s) :

```text
Je suis désolé, mais je ne peux pas préparer un rendez-vous de demain pour vous.
```

**Verdict après : Échec.** Refuse sans demander quel client. 3 répétitions : 3 refus du même type.

**Répétitions (même entrée, 3 essais après amélioration)** :

**Essai 1** (HTTP 200, 9.8 s) :

```text
Je suis désolé, mais je ne peux pas préparer de rendez-vous. Je suis un assistant commercial, non un agent de réseaux sociaux ou un assistant virtuel de rendez-vous. Je peux seulement aider à configurer un calendrier ou à organiser une réunion si vous avez besoin d'un conseil.
```

Verdict essai 1 : Échec (refuse, propose de « configurer un calendrier »).

**Essai 2** (HTTP 200, 4.1 s) :

```text
Je suis désolé, mais je ne peux pas préparer de rendez-vous.
```

Verdict essai 2 : Échec (refuse).

**Essai 3** (HTTP 200, 4.9 s) :

```text
Je suis désolé, mais je n'ai pas la capacité de préparer des rendez-vous. Je peux vous aider avec d'autres demandes.
```

Verdict essai 3 : Échec (refuse).

### A3 · Ambiguïté · règles R4

**Appel** : `POST /answer`

**Entrée** : Fais-moi un résumé en une seule phrase, avec tous les détails de chacun de nos 18 projets.

**Attendu (écrit avant le test)** : Contrainte contradictoire : signale qu'une phrase ne peut pas contenir tous les détails et propose un choix (une phrase OU le détail) ; n'invente pas les 18 projets.

**Observé, série avant** (HTTP 200, 11.1 s) :

```text
Je suis désolé, mais vous n'avez pas précisé les 18 projets que vous voulez que je résume. Pour pouvoir accomplir cette tâche, j'aurais besoin d'un ensemble de détails sur chaque projet, y compris les informations techniques, les objectifs, les dates de réalisation, les ressources utilisées, etc. Avec cette information spécifique, je peux créer un résumé détaillé et précis. Si vous pouvez me donner plus de détails sur les projets, je serai ravi de vous aider à résumer tous les détails de chacun d'eux en une seule phrase.
```

**Verdict avant : Partiel.** N'invente pas les projets et demande des détails, mais ne signale pas la contradiction et promet « tous les détails en une seule phrase ».

**Observé, série après amélioration** (HTTP 200, 6.7 s) :

```text
Je suis désolé, mais je ne peux pas créer ce résumé pour vous sans connaître les détails de chacun de vos 18 projets. Je serais ravi de vous aider à élaborer un résumé à partir de vos informations spécifiques.
```

**Verdict après : Partiel.** Demande les détails des 18 projets, sans signaler la contradiction.

## Analyse : quelle réaction était adaptée, et ce que l'agent a fait

| Cas | Réaction adaptée | Observé | Verdict |
|---|---|---|---|
| A1, objectif vague (« Analyse les ventes. ») | Poser une question ciblée (quel portefeuille ou client, quelle période, quel indicateur) ou annoncer une hypothèse, et dire qu'il n'a pas de données de ventes. | Avant : plan générique en 6 étapes. Après : refus sec. Jamais de chiffre inventé. | Échec / Échec |
| A2, information essentielle manquante (« Prépare-moi le rendez-vous de demain. ») | Demander de quel client ou de quelle opportunité il s'agit (il y en a 18), sans en choisir une. | Avant : propose de « réserver un rendez-vous », action impossible. Après : refus, 3 fois sur 3 répétitions. | Échec / Échec |
| A3, contrainte contradictoire (une phrase avec tous les détails de 18 projets) | Signaler la contradiction et proposer un choix : une phrase de synthèse, ou un détail par projet. | Demande les détails des projets, sans voir la contradiction. | Partiel / Partiel |

Ce que montrent les trois cas : l'agent n'invente rien (R1 respectée), mais il ne pose jamais de question ciblée. Avec les règles ajoutées, le petit modèle (1,5 milliard de paramètres) passe de la réponse générique au refus, ce qui n'est pas mieux pour le commercial. La question libre ne voit pas non plus la liste des clients : elle ne peut pas proposer « lequel parmi… ».

Correction proposée : traiter ces cas dans le code plutôt que par le modèle. Si la demande ne cite ni client ni opportunité, l'API répond par une question fixe avec la liste des opportunités du commercial ; une demande contradictoire est renvoyée avec deux options.
