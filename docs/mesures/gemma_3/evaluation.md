# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 03:18. Modèle de génération : `gemma2:2b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**28/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 4 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 14/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 64 s, maximum 80 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 23 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 4/6 | 64 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 3/3 | ✅ | 3/3 | 76 s | ✅ |
| Nordic Food Industries | modele | 3/3 | 3/3 | ✅ | 3/3 | 65 s | ✅ |
| Alimenta Distribution | mixte | 2/3 | 3/3 | ✅ | 3/3 | 60 s | ❌ |
| PepsiCo | simule | 0/3 | 3/3 | ✅ | 3/3 | 80 s | ❌ |
| Danone | modele | 3/3 | 3/3 | ✅ | 3/3 | 56 s | ✅ |
| Nestlé | modele | 3/3 | 3/3 | ✅ | 3/3 | 62 s | ✅ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Quels sont les objectifs de formulation que vous souhaitez atteindre avec cette nouvelle gamme de boissons fonctionnelles, et quelles contraintes techniques et budgétaires devez-vous prendre en compte ? *(Comprendre les objectifs de la nouvelle gamme de boissons fonctionnelles pour identifier les priorités et les contraintes techniques et budgétaires.)*
- [Calendrier] Avez-vous déjà défini un calendrier pour la mise en place de cette nouvelle gamme de boissons fonctionnelles, et si oui, quel est le délai souhaité pour la mise en marché ? *(Identifier le calendrier de lancement et les échéances clés pour la mise en place de la nouvelle gamme.)*
- [Critères de décision] Avez-vous déjà défini les profils aromatiques que vous souhaitez intégrer à cette nouvelle gamme de boissons fonctionnelles, et si oui, quels sont les critères de décision pour choisir les arômes les plus pertinents ? *(Comprendre les profils aromatiques souhaités et les critères de décision pour choisir les arômes les plus pertinents.)*

**Nordic Food Industries**
- [Besoin réel] Dans le contexte de votre demande d'alternatives végétales, quel type de formulation végétale vous intéresse le plus et pourquoi ? *(Comprendre les priorités et les objectifs du client en matière de formulation végétale.)*
- [Calendrier] Avez-vous déjà une idée de la période de lancement souhaitée pour la formulation végétale ? *(Identifier le calendrier de projet et les échéances clés.)*
- [Contraintes techniques] Quelles contraintes techniques ou budgétaires impacteraient la mise en place d'une formulation végétale ? *(Déterminer les contraintes techniques et budgétaires qui pourraient influencer la faisabilité d'une formulation végétale.)*

**Alimenta Distribution**
- [Contraintes budgétaires] Quelles sont les contraintes techniques ou budgétaires que vous pourriez rencontrer dans le développement de cette nouvelle référence aromatique ? *(Identifier les contraintes techniques ou budgétaires potentielles pour le développement de la nouvelle référence.)*
- [Calendrier] Avez-vous un calendrier précis pour la mise en place de cette nouvelle référence aromatique ? *(Identifier le calendrier de mise en place de la nouvelle référence aromatique.)*

**PepsiCo** : aucune question du modèle retenue, plan B utilisé

**Danone**
- [Objectifs du client] Avez-vous déjà envisagé d'intégrer des alternatives végétales dans vos produits laitiers, et si oui, quel type de produits vous intéresse particulièrement ? *(Comprendre les priorités du client en matière d'alternatives végétales et ses projets potentiels.)*
- [Contraintes techniques] Quelles contraintes techniques ou budgétaires pourriez-vous rencontrer en développant une alternative végétale pour vos produits laitiers ? *(Identifier les contraintes techniques et budgétaires qui pourraient influencer la proposition de solutions.)*
- [Calendrier] Quel est votre calendrier approximatif pour la mise en place de nouvelles alternatives végétales dans vos produits laitiers ? *(Déterminer le calendrier de mise en place des alternatives végétales et s'assurer de la faisabilité de la proposition.)*

**Nestlé**
- [Besoin réel] Avez-vous déjà envisagé d'autres types de saveurs pour votre boisson nutritionnelle, en dehors de l'amertume, afin de la rendre plus agréable à boire ? *(Comprendre les préférences de la clientèle et les types de saveurs envisagés.)*
- [Contraintes techniques] Quelles sont les contraintes techniques que vous rencontrez actuellement pour la formulation de votre boisson nutritionnelle, et comment cela pourrait impacter la mise en place d'une solution d'arômes ? *(Identifier les contraintes techniques et leur impact sur la solution d'arômes.)*
- [Calendrier] Quel est votre calendrier approximatif pour la mise en place de la solution d'arômes pour votre boisson nutritionnelle, et quelles sont les échéances clés à respecter ? *(Déterminer le calendrier de mise en place et les échéances clés pour la solution d'arômes.)*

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
