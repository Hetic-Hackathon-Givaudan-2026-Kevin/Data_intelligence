# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 03:09. Modèle de génération : `qwen2.5:1.5b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**29/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 5 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 17/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 33 s, maximum 44 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 13 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 5/6 | 33 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 2/3 | ✅ | 3/3 | 44 s | ✅ |
| Nordic Food Industries | modele | 3/3 | 2/3 | ✅ | 3/3 | 31 s | ✅ |
| Alimenta Distribution | modele | 3/3 | 3/3 | ✅ | 3/3 | 31 s | ✅ |
| PepsiCo | mixte | 2/3 | 2/3 | ✅ | 3/3 | 37 s | ❌ |
| Danone | modele | 3/3 | 3/3 | ✅ | 3/3 | 32 s | ✅ |
| Nestlé | modele | 3/3 | 2/3 | ✅ | 2/3 | 35 s | ✅ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Quels sont les objectifs du client pour la nouvelle gamme de boissons fonctionnelles ? *(Comprendre les besoins spécifiques du client concernant la nouvelle gamme de boissons fonctionnelles.)*
- [Objectifs du client] Quelle est la nature du projet existant et de l'évolution du portefeuille concernant la gamme aromatique ? *(Comprendre les spécificités du projet existant et de l'évolution du portefeuille pour évaluer l'intérêt d'une extension.)*
- [Contraintes techniques] Quelles sont les contraintes techniques et budgétaires liées à la formulation de la nouvelle gamme de boissons fonctionnelles ? *(Comprendre les contraintes techniques et budgétaires pour évaluer la faisabilité de la nouvelle gamme.)*

**Nordic Food Industries**
- [Objectifs du client] Quels sont les besoins spécifiques de votre entreprise concernant les alternatives végétales ? *(Identifier les besoins spécifiques de la clientèle pour les alternatives végétales)*
- [Contraintes budgétaires] Quels sont les contraintes budgétaires actuelles de votre entreprise ? *(Identifier les contraintes budgétaires actuelles de la clientèle)*
- [Objectifs du client] Quels sont les projets actifs de votre entreprise concernant la texture des produits ? *(Identifier les projets actifs de la clientèle concernant la texture des produits)*

**Alimenta Distribution**
- [Besoin réel] Quelles sont les principales tendances de consommation observées dans le secteur alimentaire en ce moment? *(Identifier les tendances de consommation actuelles pour comprendre les besoins potentiels de la clientèle.)*
- [Contraintes techniques] Quelle est la demande potentielle pour une nouvelle référence aromatique pour une marque de distributeur, et comment pourrait-elle être exploitée dans le marché? *(Vérifier si la demande existe et identifier les opportunités commerciales potentielles.)*
- [Contraintes budgétaires] Quelles sont les contraintes budgétaires et techniques à prendre en compte pour la mise en place d'une nouvelle référence aromatique pour une marque de distributeur? *(Déterminer les coûts et les limites techniques pour la réalisation de la nouvelle référence.)*

**PepsiCo**
- [Objectifs du client] Quels sont les objectifs du client pour la réduction du sucre dans la gamme de boissons? *(Identifiez les objectifs du client pour la réduction du sucre dans la gamme de boissons.)*
- [Objectifs du client] Quelle est la demande récente concernant la réduction du sel dans les snacks? *(Recherchez la demande récente concernant la réduction du sel dans les snacks.)*

**Danone**
- [Objectifs du client] Quels sont les avantages potentiels de la production d'un produit laitier végétal pour Danone ? *(Identifier les bénéfices potentiels de la production de produits laitiers végétaux pour l'entreprise.)*
- [Contraintes techniques] Quelles sont les principales contraintes techniques à considérer pour la production de produits laitiers végétaux ? *(Analyser les obstacles techniques à la production de produits laitiers végétaux pour évaluer leur impact sur la faisabilité de la proposition.)*
- [Calendrier] Quelle est la date de lancement prévue pour le premier produit laitier végétal que Danone envisage de proposer ? *(Déterminer la date de lancement du premier produit laitier végétal pour établir un calendrier de mise en marché.)*

**Nestlé**
- [Objectifs du client] Quels sont les besoins spécifiques de la clientèle de Nestlé dans le domaine de la nutrition ? *(Identifier les besoins spécifiques de la clientèle pour laquelle la réponse à cette question est utile.)*
- [Contraintes techniques] Quels sont les contraintes techniques de la formulation actuellement à confirmer pour la boisson nutritionnelle ? *(Rappeler les contraintes techniques à confirmer pour la boisson nutritionnelle.)*
- [Objectifs du client] Quels sont les intérêts exprimés par la clientèle de Nestlé concernant les nouveaux goûts pour la barre protéinée ? *(Identifier les intérêts exprimés par la clientèle concernant les nouveaux goûts pour la barre protéinée.)*

## Détail : recherche

| Requête (intitulé de l'opportunité) | Client attendu | Top 1 | Top 3 |
|---|---|---|---|
| Nouvelle gamme de boissons fonctionnelles | Maison Nova Drinks | ✅ | ✅ |
| Extension d'une gamme aromatique | Maison Nova Drinks | ✅ | ✅ |
| Développement d'une formulation végétale | Nordic Food Industries | ✅ | ✅ |
| Amélioration de la texture d'un produit | Nordic Food Industries | ✅ | ✅ |
| Optimisation d'une formulation existante | Nordic Food Industries | ✅ | ✅ |
| Nouvelle référence aromatique pour une marque de distributeur | Alimenta Distribution | ✅ | ✅ |
| Réduction du sucre sur une gamme de boissons | PepsiCo | ✅ | ✅ |
| Snacks à teneur réduite en sel | PepsiCo | ✅ | ✅ |
| Nouvelle saveur saisonnière pour une boisson | PepsiCo | ✅ | ✅ |
| Alternative végétale à un produit laitier | Danone | ✅ | ✅ |
| Masquage d'amertume sur une boisson enrichie en protéines | Nestlé | ✅ | ✅ |
| Extension de la gamme de barres protéinées | Nestlé | ✅ | ✅ |

## Détail : nom du client

| Nom saisi | Résultat attendu | Réussi |
|---|---|---|
| `pepsico` | PepsiCo | ✅ |
| `NESTLE` | Nestlé | ✅ |
| `nordic food` | Nordic Food Industries | ✅ |
| `Maison Nova` | Maison Nova Drinks | ✅ |
| `  danone ` | Danone | ✅ |
| `alimenta distribution` | Alimenta Distribution | ✅ |
| `Coca-Cola` | refus | ✅ |
| `Unilever` | refus | ✅ |
| `xyz` | refus | ✅ |
| `n` | refus | ✅ |
| `(vide)` | refus | ✅ |
| `Pepsi Danone` | refus | ✅ |

## Limites de cette évaluation

- Les cas sont écrits par l'équipe Data, sur 6 clients fictifs : les résultats ne se généralisent pas.
- « Ancrée » et « sans fuite » sont des contrôles automatiques par mots-clés. Ils ne jugent pas la pertinence.
- La pertinence des questions doit être relue par un humain, idéalement un commercial senior.
- Une seule exécution par cas : un petit modèle peut donner un résultat différent d'une fois à l'autre.
