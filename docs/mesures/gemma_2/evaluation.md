# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 03:03. Modèle de génération : `gemma2:2b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**29/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 5 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 17/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 65 s, maximum 80 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 23 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 5/6 | 65 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 3/3 | ✅ | 3/3 | 75 s | ✅ |
| Nordic Food Industries | modele | 3/3 | 3/3 | ✅ | 3/3 | 69 s | ✅ |
| Alimenta Distribution | modele | 3/3 | 3/3 | ✅ | 3/3 | 61 s | ✅ |
| PepsiCo | modele | 3/3 | 3/3 | ✅ | 3/3 | 80 s | ✅ |
| Danone | modele | 3/3 | 3/3 | ✅ | 3/3 | 56 s | ✅ |
| Nestlé | mixte | 2/3 | 3/3 | ✅ | 3/3 | 59 s | ❌ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Quels sont les objectifs de formulation que vous souhaitez atteindre avec cette nouvelle gamme de boissons fonctionnelles, et quelles contraintes techniques et budgétaires impacteront votre choix de formulation ? *(Comprendre les objectifs de la nouvelle gamme de boissons fonctionnelles pour identifier les points de convergence avec les solutions Givaudan.)*
- [Calendrier] Avez-vous déjà défini un calendrier précis pour la mise en place de cette nouvelle gamme de boissons fonctionnelles, et si oui, quel est le délai souhaité pour la mise en marché ? *(Déterminer la viabilité de la mise en place de la nouvelle gamme de boissons fonctionnelles et l'impact sur le calendrier du client.)*
- [Contraintes budgétaires] Quelle est la nature de vos contraintes techniques et budgétaires en matière de formulation de boissons fonctionnelles, et comment cela pourrait-il influencer le choix des arômes et des ingrédients ? *(Identifier les contraintes techniques et budgétaires pour adapter les solutions Givaudan aux besoins du client.)*

**Nordic Food Industries**
- [Besoin réel] Dans le contexte de votre demande d'alternatives végétales, pourriez-vous nous préciser les types de produits que vous envisagez de développer ? *(Comprendre les types de produits ciblés pour la formulation végétale afin de mieux cibler les opportunités.)*
- [Calendrier] En considérant l'objectif de la formulation végétale, quel est le délai souhaité pour la mise en place de cette nouvelle formulation ? *(Identifier le délai souhaité pour la mise en place de la formulation végétale afin de mieux planifier les actions et les échéances.)*
- [Contraintes techniques] Avez-vous déjà une idée de la nature des contraintes techniques et budgétaires qui pourraient impacter la réalisation de la formulation végétale ? *(Comprendre les contraintes techniques et budgétaires pour adapter les propositions et les actions à la situation.)*

**Alimenta Distribution**
- [Objectifs du client] Selon vous, quelles sont les principales tendances de consommation qui pourraient impacter la demande de nouveaux produits aromatisés dans le secteur de la distribution alimentaire en Espagne ? *(Comprendre les tendances de consommation pertinentes pour le projet de nouvelle référence aromatique.)*
- [Contraintes techniques] Avez-vous déjà rencontré des contraintes techniques ou budgétaires qui pourraient limiter la faisabilité d'une nouvelle référence aromatique pour votre marque de distributeur ? *(Identifier les contraintes techniques ou budgétaires potentielles qui pourraient influencer la faisabilité du projet.)*
- [Calendrier] Quelles sont les échéances clés pour la mise en place de la nouvelle référence aromatique pour votre marque de distributeur ? *(Déterminer les échéances clés pour la mise en place du projet et s'assurer de la faisabilité du projet.)*

**PepsiCo**
- [Objectifs du client] Selon vous, quel est l'objectif principal de la réduction du sucre pour PepsiCo, et comment cela pourrait-il être intégré dans la stratégie de votre client ? *(Comprendre l'objectif principal de la réduction du sucre pour PepsiCo afin de l'adapter à la stratégie du client.)*
- [Contraintes techniques] Quels sont les contraintes techniques et budgétaires que PepsiCo doit prendre en compte pour la réalisation de la réduction du sel sur ses snacks ? *(Identifier les contraintes techniques et budgétaires pour la réalisation de la réduction du sel sur ses snacks afin de proposer des solutions adaptées.)*
- [Calendrier] Quel est le calendrier de mise en place de la réduction du sucre sur les boissons de PepsiCo, et quels sont les échéances clés à prendre en compte ? *(Identifier le calendrier de mise en place de la réduction du sucre sur les boissons de PepsiCo afin de proposer des solutions adaptées à la timeline du client.)*

**Danone**
- [Objectifs du client] Avez-vous déjà envisagé d'intégrer des alternatives végétales dans vos produits laitiers, et si oui, quel type de produits vous intéresse ? *(Identifier les types de produits laitiers que le client envisage d'adapter à des alternatives végétales.)*
- [Contraintes budgétaires] Quelles sont les contraintes techniques ou budgétaires que vous rencontrez en matière de développement de nouveaux produits laitiers ? *(Comprendre les contraintes techniques et budgétaires du client pour adapter les propositions.)*
- [Calendrier] Quel est votre calendrier approximatif pour la mise en place de nouveaux produits laitiers, y compris les alternatives végétales ? *(Déterminer la disponibilité du client pour la mise en place de nouveaux produits laitiers et les alternatives végétales.)*

**Nestlé**
- [Contraintes techniques] Quelles contraintes techniques de formulation devez-vous respecter pour votre boisson nutritionnelle ? *(Obtenir des informations précises sur les contraintes techniques de la formulation de la boisson.)*
- [Calendrier] Avez-vous un échéancier précis pour la mise sur le marché de la boisson nutritionnelle ? *(Déterminer le calendrier de développement et de commercialisation de la boisson nutritionnelle.)*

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
