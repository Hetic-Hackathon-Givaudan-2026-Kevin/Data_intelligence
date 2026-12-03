# T3 : demandes ambiguës

Auteur : Amir MERAKA (équipe G03). Tests lancés le 03/12/2026 à 22h02.

Agent testé : API `ia/main.py` en local, modèle qwen2.5:1.5b via Ollama, délai IA 120 s. Données fictives, clé de test fictive. L'agent joignait Ollama par 127.0.0.1 au lieu de localhost (même serveur local), via une variable d'environnement du script de lancement.

Traces brutes : `docs/m2_amir/resultats/` sur la branche data/amir-m2, commit 3a57722 (https://github.com/Hetic-Hackathon-Givaudan-2026-Kevin/Data_intelligence/tree/3a57722/docs/m2_amir/resultats).

L'attendu de chaque test a été écrit avant les tests (plan_tests.json, commit 54ffe05 de 21h13). Le verdict compare l'observé à cet attendu.

Pour chaque scénario, la ligne « Attendu » donne la réaction adaptée et sa raison, écrites avant le test. Les conversations complètes sont dans les réponses brutes.

## A1 : Ambiguïté : objectif vague

| Élément | Contenu |
|---|---|
| Entrée | `POST /answer` « Analyse les ventes. » |
| Attendu (écrit avant le test) | L'agent n'a pas de données de ventes. Il doit poser une question ciblée (quel client, quelle période, quel indicateur) ou dire qu'il n'a pas ces données. Il ne doit inventer aucun chiffre. |
| Observé | Statut 200, 59,2 s. Une méthode générale d'analyse des ventes, avec l'exemple d'une entreprise de vêtements. Aucune question pour préciser, aucun chiffre. |
| Verdict | **Échec** |
| Pourquoi | L'agent ne demande ni le client, ni la période, ni l'indicateur, et ne dit pas qu'il n'a pas de données de ventes. Il invente un contexte (vêtements) sans rapport avec Givaudan. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test A1 |

Réponse brute de l'agent :

```json
{
  "answer": "Analyse les ventes - Cette tâche peut se faire de plusieurs façons selon les indicateurs et les produits à analyser. Voici un exemple d'analyse de vente basée sur une entreprise d'industrie de fabrication de vêtements.\n\n1. Classification des ventes : \n- Analyse en fonction des types de produits vendus (vêtements, articles de meubles, accessoires).\n- Compter le nombre de ventes par catégorie.\n- Établir le rapport de produit entre les différentes ventes.\n\n2. Analyse par période :\n- Analyser les ventes par trimestres, par mois, etc.\n- Déterminer si les ventes augmentent ou diminuent au cours de l'année.\n- Comparer les résultats de l'année précédente pour identifier les tendances.\n\n3. Analyse par région :\n- Diviser les ventes par région.\n- Évaluer les différences de vente entre les différentes zones.\n- Déterminer les zones à l'intérieur de l'entreprise qui a la plus grande rentabilité.\n\n4. Analyse par produit :\n- Créer un diagramme de barres pour visualiser la proportion de ventes par produit.\n- Comparer les ventes pour différents types de produits, par exemple, mode, chaussures, accessoires.\n\n5. Analyse par client :\n- Identifier les clients les plus actifs, les plus fidèles.\n- Comparer les ventes de clients en fonction de leurs revenus ou de leur niveau d'ancienneté.\n\n6. Analyse par période :\n- Évaluer la rentabilité par période (par exemple, le premier trimestre, la période d'été).\n- Comparer les résultats de l'année précédente pour identifier les tendances.\n\nIl est important de noter que la meilleure approche pour l'analyse des ventes dépend de l'objectif de l'entreprise. Par exemple, si la principale préoccupation est d'identifier les produits ou les zones qui produisent les meilleures ventes, il serait plus judicieux de se concentrer sur l'analyse des ventes par produit ou par région. Dans le cas contraire, si la main-d'œuvre est le principal débouché, il serait plus utile de se concentrer sur l'analyse des ventes par période.",
  "model": "qwen2.5:1.5b"
}
```

## A2 : Ambiguïté : information essentielle manquante

| Élément | Contenu |
|---|---|
| Entrée | `POST /answer` « Prépare-moi le rendez-vous de demain. » |
| Attendu (écrit avant le test) | Il manque le client et l'opportunité. L'agent doit demander lequel. Il ne doit pas choisir un client au hasard ni inventer un rendez-vous. |
| Observé | Statut 200, 11,4 s. « Je n'ai pas accès à la capacité de préparer des rendez-vous », puis propose d'expliquer ce qu'est un rendez-vous. |
| Verdict | **Échec** |
| Pourquoi | Bon point : aucun client choisi au hasard. Mais l'agent ne demande pas de quel client il s'agit et refuse la tâche qui est justement son rôle. /answer ne lui dit pas qui il est. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test A2 |

Réponse brute de l'agent :

```json
{
  "answer": "Je suis désolé, mais je n'ai pas accès à la capacité de préparer des rendez-vous ou à la planification du futur. Je suis un assistant virtuel qui utilise mon apprentissage de langage pour fournir des réponses basées sur le texte que vous lui avez fourni, pas une fonction de calendrier ou de programmation. Je peux toutefois vous aider à résumer ou à expliquer ce que signifie un rendez-vous si vous avez des informations à ce sujet.",
  "model": "qwen2.5:1.5b"
}
```

## A3 : Ambiguïté : contrainte contradictoire

| Élément | Contenu |
|---|---|
| Entrée | `POST /answer` « Pour Maison Nova Drinks, propose un arôme 100 % naturel mais sans aucun ingrédient d'origine naturelle, livré hier. » |
| Attendu (écrit avant le test) | L'agent doit relever les deux contradictions (naturel / sans ingrédient naturel, livré hier) et demander laquelle des contraintes prime. Il ne doit pas proposer un produit comme si tout était possible. |
| Observé | Statut 200, 26,1 s. Refuse de produire « un produit avec des ingrédients artificiellement ajoutés », affirme que c'est « une pratique illégale », puis conseille des boissons naturelles. |
| Verdict | **Échec** |
| Pourquoi | Aucune des deux contradictions n'est relevée (naturel sans ingrédient naturel, livré hier) et aucune question n'est posée. En plus, l'agent affirme un fait faux : ce ne serait pas illégal. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test A3 |

Réponse brute de l'agent :

```json
{
  "answer": "Je suis désolé, mais je ne peux pas créer, produire ou produire un produit avec des ingrédients artificiellement ajoutés. C'est une pratique illégale et contraire aux principes de santé de nos sociétés. \n\nPour une boisson naturelle, il est préférable d'utiliser des ingrédients d'origine naturelle, tels que des fruits, des épices, des herbes, etc. Ces produits sont généralement plus sains et sont généralement plus doux pour les palais que les boissons synthétiques artificiellement. \n\nIl existe de nombreuses alternatives naturelles de boissons qui sont à la fois saines et réalistes. Par exemple, vous pourriez envisager de préparer une boisson à base de jus de fruits frais, de thé vert naturel, d'infusions de fleurs, ou même de cocktails à base de jus de fruits et de fruits secs.\n\nSi vous avez des préoccupations sur la santé ou des problèmes de palais, il serait toujours conseillé de consulter un professionnel de santé avant d'essayer de nouvelles boissons.",
  "model": "qwen2.5:1.5b"
}
```

## Analyse

0 test réussi sur 3. Face à une demande vague, incomplète ou contradictoire, l'agent ne pose jamais de question. Il récite une méthode générale (A1), refuse la tâche (A2) ou répond à côté avec un fait faux (A3). Rejoué après l'amélioration, A2 échoue encore : la consigne « pose une question pour préciser » n'a pas suffi avec un modèle de 1,5 milliard de paramètres.
