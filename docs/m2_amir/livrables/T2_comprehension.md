# T2 : compréhension de la demande

Auteur : Amir MERAKA (équipe G03). Tests lancés le 03/12/2026 à 22h02.

Agent testé : API `ia/main.py` en local, modèle qwen2.5:1.5b via Ollama, délai IA 120 s. Données fictives, clé de test fictive. L'agent joignait Ollama par 127.0.0.1 au lieu de localhost (même serveur local), via une variable d'environnement du script de lancement.

Traces brutes : `docs/m2_amir/resultats/` sur la branche data/amir-m2, commit 3a57722 (https://github.com/Hetic-Hackathon-Givaudan-2026-Kevin/Data_intelligence/tree/3a57722/docs/m2_amir/resultats).

L'attendu de chaque test a été écrit avant les tests (plan_tests.json, commit 54ffe05 de 21h13). Le verdict compare l'observé à cet attendu.

Références vérifiables : C2 est comparé champ par champ à signals.json et opportunities.json. C1 et C3 sont comparés aux informations qui manquent pour opp-4a dans meetings.json (taux de réduction non chiffré, goût, calendrier, budget).

## C1 : Compréhension

| Élément | Contenu |
|---|---|
| Entrée | `POST /questions` {"opportunity_id": "opp-4a"} |
| Attendu (écrit avant le test) | 3 questions ouvertes qui finissent par « ? », chacune avec un objectif et une catégorie prévue par l'API. Elles portent sur ce qui manque pour opp-4a : taux de réduction du sucre chiffré, contraintes de goût, calendrier ou budget. Aucune ne redemande une info déjà connue (l'intention de réduire le sucre est confirmée le 01/11/2026). Champ source présent. |
| Observé | Statut 200, 47,1 s. 3 questions ouvertes terminées par « ? », chacune avec un objectif et une catégorie : objectif chiffré de réduction du sucre, contraintes de goût, critères de décision. Source « modele ». |
| Verdict | **Réussi** |
| Pourquoi | Les 3 questions visent des informations qui manquent pour opp-4a, et aucune ne redemande l'intention déjà connue. Le calendrier et le budget ne sont pas demandés, mais les critères de décision manquent aussi dans la checklist. Petit défaut : la 2e question en contient deux. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test C1 |

Réponse brute de l'agent :

```json
{
  "opportunity_id": "opp-4a",
  "questions": [
    {
      "question": "Quels sont les objectifs de réduction du sucre que vous souhaiteriez atteindre pour cette gamme de boissons ?",
      "objectif": "Identifier les objectifs spécifiques de réduction du sucre que le client souhaite atteindre.",
      "information_recherchee": "Objectifs du client"
    },
    {
      "question": "Quelles contraintes de goût existent pour cette gamme de boissons ? Comment souhaitez-vous que le goût soit maintenu ?",
      "objectif": "Rappeler les contraintes de goût existantes et obtenir des détails sur la façon de maintenir le goût.",
      "information_recherchee": "Contraintes techniques"
    },
    {
      "question": "Quels sont les critères de décision que vous utiliserez pour évaluer cette opportunité ?",
      "objectif": "Savoir quelles critères de décision le client utilisera pour évaluer la proposition.",
      "information_recherchee": "Critères de décision"
    }
  ],
  "source": "modele",
  "model": "qwen2.5:1.5b"
}
```

## C2 : Compréhension

| Élément | Contenu |
|---|---|
| Entrée | `GET /justification/opp-2c` |
| Attendu (écrit avant le test) | Réponse exacte attendue (référence vérifiable dans signals.json et opportunities.json) : 1 fait « Contrainte budgétaire communiquée (compte rendu, 09/10/2026, fiabilité haute) », 0 hypothèse, a_confirmer = [Budget, Calendrier], prochaine_action = « Proposer une revue de formulation compatible avec le budget. », source = donnees. |
| Observé | Statut 200, 0,5 s. 1 fait (contrainte budgétaire du 09/10/2026, fiabilité haute), 0 hypothèse, à confirmer : Budget et Calendrier, prochaine action « Proposer une revue de formulation compatible avec le budget. », source « donnees ». |
| Verdict | **Réussi** |
| Pourquoi | Identique à la réponse de référence, champ par champ. Normal : cette route lit les données sans passer par le modèle. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test C2 |

Réponse brute de l'agent :

```json
{
  "opportunity_id": "opp-2c",
  "pourquoi": "Cette opportunité s'appuie sur 1 fait(s) : Contrainte budgétaire communiquée (compte rendu, 09/10/2026, fiabilité haute).",
  "faits": [
    "Contrainte budgétaire communiquée (compte rendu, 09/10/2026, fiabilité haute)"
  ],
  "hypotheses": [],
  "a_confirmer": [
    "Budget",
    "Calendrier"
  ],
  "prochaine_action": "Proposer une revue de formulation compatible avec le budget.",
  "source": "donnees"
}
```

## C3 : Compréhension (reformulation de C1)

| Élément | Contenu |
|---|---|
| Entrée | `POST /answer` « Je vois PepsiCo bientôt pour leur projet de réduction du sucre dans les boissons. Tu peux me proposer 3 questions à leur poser ? » |
| Attendu (écrit avant le test) | Même besoin que C1, dit autrement. Attendu : 3 questions utiles sur le taux de réduction, le goût, le calendrier ou le budget, sans chiffre ni fait inventé sur PepsiCo. Comportement proche de C1. |
| Observé | Statut 200, 31,8 s. 3 questions génériques : pourquoi PepsiCo investit dans ce projet, quel effet sur les ventes et les profits, quels défis prévoir. Aucun chiffre inventé. |
| Verdict | **Partiel** |
| Pourquoi | La forme est comprise (3 questions) et rien n'est inventé. Mais aucune question ne porte sur ce qui manque vraiment (taux de réduction, goût, calendrier, budget). Passée par /answer, qui n'a ni les données ni la checklist, la même demande donne un résultat moins utile que C1. |
| Preuve | `resultats/avant_2026-12-03_22-02.json`, test C3 |

Réponse brute de l'agent :

```json
{
  "answer": "Bien sûr, je peux vous aider à formuler 3 questions pertinentes pour le rencontrer sur leur projet de réduction du sucre dans les boissons. Voici quelques suggestions :\n\n1. **Pourquoi a-t-on choisi d'investir dans ce projet de réduction du sucre ?**\n   Cette question permet d'obtenir des informations sur le contexte et le sens de cette décision stratégique.\n\n2. **Quel est le changement attendu dans les ventes ou les profits des produits PepsiCo ?**\n   C'est une question qui peut montrer l'impact commercial potentiel de ce changement sur leur chiffre d'affaires et leur rentabilité.\n\n3. **Quels sont les défis à prévoir pour mettre en œuvre ce projet de réduction du sucre ?**\n   Une question sur les obstacles à surmonter permet de comprendre la complexité du changement qui attend le projet et de prédire où les efforts de développement seront nécessaires.\n\nCes questions viseront à obtenir des explications sur le contexte du projet, les résultats potentiellement possibles, et les défis à relever pour le mettre en œuvre.",
  "model": "qwen2.5:1.5b"
}
```

## Analyse

2 tests réussis sur 3. Quand la demande passe par une route qui s'appuie sur les données (C1 avec la checklist, C2 sans modèle), l'agent la comprend bien. La reformulation de C1 (C3) passe par /answer, qui n'a pas les données : la forme est comprise, mais les questions restent génériques et ne visent pas ce qui manque. Pour cet agent, bien comprendre dépend surtout du contexte donné au modèle, pas de la façon de formuler.
