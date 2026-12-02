# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 02:48. Modèle de génération : `gemma2:2b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**27/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 3 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 10/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 66 s, maximum 75 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 21 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 3/6 | 66 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 3/3 | ✅ | 3/3 | 70 s | ✅ |
| Nordic Food Industries | mixte | 1/3 | 3/3 | ✅ | 3/3 | 70 s | ❌ |
| Alimenta Distribution | simule | 0/3 | 3/3 | ✅ | 3/3 | 61 s | ❌ |
| PepsiCo | modele | 3/3 | 3/3 | ✅ | 1/3 | 75 s | ✅ |
| Danone | simule | 0/3 | 3/3 | ✅ | 3/3 | 58 s | ❌ |
| Nestlé | modele | 3/3 | 3/3 | ✅ | 3/3 | 58 s | ✅ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Dans le cadre de votre projet de nouvelle gamme de boissons fonctionnelles, quels sont les objectifs que vous souhaitez atteindre avec cette innovation ? *(Comprendre les objectifs du client pour la nouvelle gamme de boissons fonctionnelles afin de déterminer la faisabilité et la pertinence de l'opportunité.)*
- [Contraintes techniques] Quels sont les contraintes techniques que vous rencontrez actuellement en termes de formulation de vos boissons ? *(Identifier les contraintes techniques du client afin de déterminer la faisabilité de l'opportunité et de proposer des solutions adaptées.)*
- [Calendrier] Avez-vous un calendrier précis pour la mise en place de la nouvelle gamme de boissons fonctionnelles ? *(Déterminer la faisabilité de l'opportunité en fonction du calendrier du client et proposer des solutions adaptées.)*

**Nordic Food Industries**
- [Contraintes techniques] Avez-vous déjà rencontré des contraintes techniques liées à l'amélioration de la texture d'un produit ? Si oui, pourriez-vous nous en dire plus sur ces contraintes ? *(Identifier les contraintes techniques potentielles et les priorités du client.)*

**Alimenta Distribution** : aucune question du modèle retenue, plan B utilisé

**PepsiCo**
- [Objectifs du client] Quel est l'objectif de réduction de sucre que vous souhaitez atteindre pour votre gamme de boissons, et quelles sont les contraintes techniques que vous envisagez pour la réalisation de cette réduction ? *(Comprendre les objectifs de réduction de sucre et les contraintes techniques du client pour la réalisation de la réduction.)*
- [Contraintes budgétaires] Quelles sont les contraintes budgétaires que vous rencontrez pour la réalisation de vos projets, et comment ces contraintes pourraient impacter vos choix de développement ? *(Identifier les contraintes budgétaires du client pour l'optimisation des projets.)*
- [Calendrier] Quel est le calendrier de mise en place de vos projets, et quelles sont les échéances clés à respecter pour chaque projet ? *(Comprendre le calendrier des projets et les échéances clés pour chaque projet.)*

**Danone** : aucune question du modèle retenue, plan B utilisé

**Nestlé**
- [Besoin réel] Avez-vous déjà rencontré des difficultés pour masquer l'amertume de vos produits protéinés, et si oui, quelles solutions avez-vous envisagées ? *(Comprendre les difficultés rencontrées par le client en matière de masking de l'amertume.)*
- [Contraintes techniques] Quelles contraintes techniques de formulation devez-vous respecter pour votre boisson nutritionnelle ? *(Identifier les contraintes techniques de la formulation de la boisson nutritionnelle.)*
- [Calendrier] Quel est le délai souhaité pour la mise en place de la solution de masking de l'amertume pour votre boisson nutritionnelle ? *(Déterminer le calendrier de mise en place de la solution de masking de l'amertume.)*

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
