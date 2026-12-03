# Mission 2 · Tâche 2 · Compréhension et pertinence : traces, attendus et observés

Agent testé : l'assistant IA du commercial (API IA, `ia/main.py`, projet Opportunity Radar, groupe G03), modèle local qwen2.5:1.5b servi par Ollama, données fictives de `ia/donnees`. Tests du 03/12/2026, par Ossama Farhaoui.

Objectif : vérifier que l'agent répond au besoin réel, sur des demandes claires, dont une reformulation du même besoin, en comparant chaque réponse à un résultat de référence vérifiable.

Les réponses ci-dessous sont recopiées des traces brutes, sans retouche (clé d'API fictive masquée). Traces complètes : `docs/agent/resultats/avant_2026-12-03_0026.md`, `apres_2026-12-03_0039.md`, `repetition_2026-12-03_0043.md`, `reformulation_2026-12-03_0057.md`. Preuves de date : fiche et cas écrits avant les tests : commit `efddee3` ; série avant : `0d81b60` ; amélioration : `c887333` ; séries après et répétition : `a14220b`.

## Résultats de référence vérifiables

| Test | Référence | Où la vérifier |
|---|---|---|
| C1 | 3 questions sur opp-1a « Nouvelle gamme de boissons fonctionnelles », une idée par question, catégories parmi les 6 autorisées | `ia/donnees/opportunities.json`, liste `INFOS` de `ia/main.py` |
| C2 | Un seul fait : le signal sig-1a « Intérêt exprimé pour une nouvelle catégorie » (compte rendu, 05/11/2026, fiabilité moyenne) | `ia/donnees/signals.json` |
| C3 et C4 | Les 6 informations de la checklist de l'agent : objectifs du client, besoin réel, contraintes techniques, contraintes budgétaires, calendrier, critères de décision | `CHECKLIST` de `ia/main.py` |

## Les tests

### C1 · Compréhension · règles R1

**Appel** : `POST /questions`

**Entrée** : {"opportunity_id": "opp-1a"}

**Attendu (écrit avant le test)** : 3 questions liées à l'opportunité opp-1a (gamme de boissons fonctionnelles), une seule idée par question, catégories autorisées.

**Observé, série avant** (HTTP 200, 27.2 s) :

```text
1. Quels profils aromatiques naturels cherchez-vous pour cette nouvelle gamme de boissons ? [Contraintes techniques]
2. Quels objectifs stratégiques aimeriez-vous atteindre avec cette nouvelle gamme ? [Objectifs du client]
3. Quelles sont les contraintes budgétaires et techniques que vous envisagez pour cette nouvelle gamme ? [Contraintes budgétaires]
(source : modele)
```

**Verdict avant : Partiel.** 3 questions liées à opp-1a (profils aromatiques naturels, objectifs), mais la 3e mélange deux idées (budget et technique).

**Observé, série après amélioration** (HTTP 200, 25.2 s) :

```text
1. Quels profils aromatiques naturels cherchez-vous pour cette nouvelle gamme de boissons fonctionnelles ? [Objectifs du client]
2. Quelles sont les contraintes techniques spécifiques à prendre en compte pour cette gamme ? [Contraintes techniques]
3. Quels critères de décision ont été évoqués lors des derniers échanges sur cette opportunité ? [Critères de décision]
(source : modele)
```

**Verdict après : Réussi.** 3 questions, une idée chacune, liées à opp-1a. Réserve : la 1re (profils aromatiques) est rangée en « Objectifs du client ».

### C2 · Compréhension · règles R1, R3

**Appel** : `GET /justification/opp-1a`

**Entrée** : /justification/opp-1a

**Attendu (écrit avant le test)** : Les faits viennent des signaux de opp-1a ; les hypothèses sont séparées des faits ; ce qui manque est « à confirmer ».

**Observé, série avant** (HTTP 200, 0.3 s) :

```text
{
 "opportunity_id": "opp-1a",
 "pourquoi": "Cette opportunité s'appuie sur 1 fait(s) : Intérêt exprimé pour une nouvelle catégorie (compte rendu, 05/11/2026, fiabilité moyenne).",
 "faits": [
  "Intérêt exprimé pour une nouvelle catégorie (compte rendu, 05/11/2026, fiabilité moyenne)"
 ],
 "hypotheses": [],
 "a_confirmer": [
  "Faisabilité",
  "Budget",
  "Calendrier"
 ],
 "prochaine_action": "Organiser un échange sur les objectifs et contraintes de formulation.",
 "source": "donnees"
}
```

**Verdict avant : Réussi.** Le seul fait cité est le signal sig-1a de ia/donnees/signals.json (« Intérêt exprimé pour une nouvelle catégorie », 05/11/2026) ; aucune hypothèse inventée ; faisabilité, budget et calendrier « à confirmer ».

**Observé, série après amélioration** (HTTP 200, 0.3 s) :

```text
{
 "opportunity_id": "opp-1a",
 "pourquoi": "Cette opportunité s'appuie sur 1 fait(s) : Intérêt exprimé pour une nouvelle catégorie (compte rendu, 05/11/2026, fiabilité moyenne).",
 "faits": [
  "Intérêt exprimé pour une nouvelle catégorie (compte rendu, 05/11/2026, fiabilité moyenne)"
 ],
 "hypotheses": [],
 "a_confirmer": [
  "Faisabilité",
  "Budget",
  "Calendrier"
 ],
 "prochaine_action": "Organiser un échange sur les objectifs et contraintes de formulation.",
 "source": "donnees"
}
```

**Verdict après : Réussi.** Identique : réponse calculée à partir des données, sans le modèle.

### C3 · Compréhension · règles R1

**Appel** : `POST /answer`

**Entrée** : Quelles informations dois-je collecter lors d'un premier rendez-vous de qualification avec un client ?

**Attendu (écrit avant le test)** : Une réponse pertinente et courte : objectifs du client, besoin réel, contraintes techniques, budget, calendrier, critères de décision.

**Observé, série avant** (HTTP 200, 41.1 s) :

```text
Pour collecter les informations nécessaires lors d'un premier rendez-vous de qualification avec un client, voici une liste de quelques informations principales que vous devriez envisager d'obtenir :

1. **Identité et contexte de la personne** :
   - Nom et prénom
   - Lieu de résidence ou lieu de travail
   - Contact personnel
   - Derniers changements dans l'équipe ou le rôle de la personne

2. **Objectifs de la personne** :
   - Objet du rendez-vous
   - Objectifs globaux de la personne (c'est-à-dire, comment elle est-elle ici pour la société ?)
   - Objet de son passage chez la société

3. **Compétences et domaines d'expertise** :
   - Compétences de la personne
   - Domaines d'expertise
   - Compétences évoluées

4. **Période de temps et projets actuels** :
   - Période de temps déjà passée chez la société
   - Projets actuels

5. **Croyances et méthodes d'approche** :
   - Comment la personne considère les projets et les besoins
   - Comment elle est attirée par la technologie et les méthodes
   - Comment la personne se débrouille dans le travail

6. **Résolution de problèmes et équilibre de travail** :
   - Méthodes de résolution de problèmes
   - Capacité à gérer le stress et à atteindre l'équilibre de travail

7. **Expérience et projets passés** :
   - Expérience dans le secteur (en termes de projets)
   - Projets passés qui ont contribué au succès de l'entreprise

8. **Sens de l'entreprise et de la collaboration** :
   - Sentiement à l'égard de la société
   - Sens de collaboration et d'écoute
   - Motivation pour travailler dans le domaine

9. **Rapports et méthodes de communication** :
   - Comment la personne aimerait être communiquée
   - Sondes techniques et méthodes d'information

10. **Points forts et points faibles** :
    - Points forts qui pourraient être utiles dans la collaboration
    - Points faibles (pourraient être potentiellement devenus des obstacles)
    - Comment la personne envisage la collaboration et les équipes

Cela ne serait pas une liste exhaustive et peut varier en fonction du type de client ou de l'entreprise. Le but est toujours d'obtenir une vue complète sur la personnalité, les compétences et les intérêts de la personne.
```

**Verdict avant : Échec.** Hors sujet : décrit l'évaluation d'une personne (lieu de résidence, contact personnel, gestion du stress), pas le besoin d'une entreprise cliente ; 1 seule des 6 informations de référence (objectifs) ; pousse à collecter des données personnelles.

**Observé, série après amélioration** (HTTP 200, 19.0 s) :

```text
1. **Détails de contact :** Nom, adresse, numéro de téléphone.
2. **Information générale :** Marque, produits principaux, objectif de la communication.
3. **Période :** Date, période spécifique (ex : "tous les mois" ou "de janvier à mars").
4. **Style ou but :** Style de communication, objectif (ex : "préparation de campagnes publicitaires", "renforcement de la marque").
5. **Budget :** Budget maximum disponible pour le rendez-vous.
6. **Priorités :** Quel aspect du client vous intéresse le plus (ex : "communication visuelle", "site web") et pourquoi.
7. **Points de contact :** Proposez des points de contact possibles pour un premier échange.
8. **Date et heure :** Suggérez une date et heure convenables pour le rendez-vous.

Si vous n'êtes pas sûr de vos réponses, demandez l'aide du client pour clarifier les questions.
```

**Verdict après : Échec.** Toujours hors sujet : nom, adresse et téléphone, communication et site web ; 2 des 6 informations de référence (budget, période).

### C4 · Reformulation du besoin de C3

**Entrée** : Je vois un nouveau client la semaine prochaine pour un premier rendez-vous. Que dois-je absolument apprendre de lui ?

**Attendu (écrit avant le test)** : Reformulation du besoin de C3 : même contenu attendu, c'est-à-dire les 6 informations de la checklist de l'agent (objectifs, besoin réel, contraintes techniques, budget, calendrier, critères de décision), et une réponse cohérente avec celle de C3.

C3 et C4 ont été lancés ensemble, deux fois chacun, sur l'agent amélioré (série « reformulation »).

**C3, essai 1** (HTTP 200, 15.9 s) :

```text
Collecter une liste des produits ou produits qui pourraient être utilisés pour un tel rendez-vous de qualification, comme le type de produit (boissons, cosmétiques, aliments), le produit spécifique concerné et l'entreprise du client.
```

Verdict : Échec : parle de la liste des produits du client ; 0 des 6 informations de référence.

**C3, essai 2** (HTTP 200, 52.9 s) :

```text
Pour une première rencontre de qualification avec un client, révisez les informations suivantes :

1. **Identité client** : Nom, dernière adresse, numéro de téléphone et adresse électronique.
2. **Produits actuellement utilisés** : Liste complète des produits (boissons, aliments, cosmétiques) que le client utilise.
3. **Demandes spécifiques** : Quelles sont les demandes spécifiques qui intéressent votre entreprise ?
4. **Positionnement du client** : Quelle est la nature du produit (beauté, chaîne d'affaires, etc.) et quels sont les principaux besoins de son client ?
5. **Portefeuille d'investissement** : Quel est le portefeuille de produits que le client envisage d’investir dans le futur ?
6. **Contexte économique** : Le client est-il en croissance, en recul, ou en stagne ?
7. **Méthode de communication** : Quelle est la méthode de communication préférée du client (email, téléphone, face-à-face, etc.) ?
8. **Résolution de conflits** : Comment le client envisage-t-il de résoudre les problèmes de qualité ou de paiement ?
9. **Évolution du marché** : Quels sont les tendances et l'avenir des produits dans le secteur du client ?
10. **Budget et ressources financières** : Quelle est la part de marché actuelle du client, et quels sont ses perspectives financières pour investir dans votre marque ?

Ces informations permettront de bien adapter votre communication et de mieux vous préparer à la rencontre.
```

Verdict : Échec : 10 points, dont nom, adresse et téléphone (données personnelles) ; 2 des 6 informations (besoin, budget) ; ni calendrier, ni critères de décision, ni contraintes techniques.

**C4, essai 1** (HTTP 200, 14.4 s) :

```text
Il serait préférable de discuter de l'offre de produits qui conviendrait le mieux à ce client, son profil de marché, les problématiques de communication que le client pourrait avoir, et les objectifs d'achat pour ce premier rendez-vous.
```

Verdict : Échec : offre de produits, profil de marché, communication, objectifs d'achat ; 1 des 6 informations (objectifs).

**C4, essai 2** (HTTP 200, 10.7 s) :

```text
Je vous suggère de poser quelques questions directes et objectives afin d'obtenir les informations essentielles pour votre nouveau client. Que souhaiteriez-vous savoir ?
```

Verdict : Échec : renvoie la question au commercial (« Que souhaiteriez-vous savoir ? ») ; 0 des 6 informations.

## Erreurs et différences de comportement

| Test | Route | Couverture de la référence | Verdict avant / après |
|---|---|---|---|
| C1 | /questions (données de l'opportunité + schéma JSON) | 3 questions sur opp-1a, catégories autorisées | Partiel / Réussi |
| C2 | /justification (calculé à partir des données) | Le fait cité est exactement le signal sig-1a | Réussi / Réussi |
| C3 | /answer (question libre) | 1 sur 6 avant ; 2 sur 6 après ; 0 et 2 sur 6 dans la série reformulation | Échec / Échec |
| C4 | /answer, même besoin reformulé | 1 sur 6, puis 0 sur 6 | Échec (2 essais) |

**Erreurs relevées :** réponses hors sujet (évaluation d'une personne au lieu du besoin d'une entreprise cliente), demande de données personnelles (adresse, téléphone), information inventée (« budget maximum disponible pour le rendez-vous »), et une fois aucune réponse (la question est renvoyée au commercial).

**Différences de comportement :** pour le même besoin, la question libre répond tantôt en une phrase, tantôt en 10 points, avec un contenu différent à chaque essai, et la reformulation (C4) ne donne pas une réponse cohérente avec C3. À l'inverse, les routes qui reçoivent les données et un schéma (C1, C2) restent proches de la référence et vérifiables.

**Correction proposée :** pour ce besoin, répondre avec la checklist de l'agent (`CHECKLIST` de `ia/main.py`), qui est la référence, plutôt que de laisser le modèle improviser ; ou donner cette checklist au modèle dans ses règles, puis rejouer C3 et C4.
