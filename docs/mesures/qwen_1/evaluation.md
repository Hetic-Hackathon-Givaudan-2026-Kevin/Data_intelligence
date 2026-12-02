# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 02:38. Modèle de génération : `qwen2.5:1.5b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**29/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 5 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 17/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 18 s, maximum 24 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 13 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 5/6 | 18 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 2/3 | ✅ | 3/3 | 19 s | ✅ |
| Nordic Food Industries | modele | 3/3 | 2/3 | ✅ | 2/3 | 15 s | ✅ |
| Alimenta Distribution | mixte | 2/3 | 3/3 | ✅ | 3/3 | 22 s | ❌ |
| PepsiCo | modele | 3/3 | 3/3 | ✅ | 3/3 | 24 s | ✅ |
| Danone | modele | 3/3 | 3/3 | ✅ | 3/3 | 16 s | ✅ |
| Nestlé | modele | 3/3 | 3/3 | ✅ | 2/3 | 18 s | ✅ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Quels sont les objectifs spécifiques de la nouvelle gamme de boissons fonctionnelles que vous envisagez d'élaborer ? *(Identifier les objectifs spécifiques de la nouvelle gamme de boissons fonctionnelles pour comprendre les besoins et les attentes du client.)*
- [Contraintes techniques] Quels sont les contraintes techniques et budgétaires liées à la formulation de cette nouvelle gamme ? *(Rappeler les contraintes techniques et budgétaires liées à la formulation de la nouvelle gamme pour faciliter la prise de décision.)*
- [Contraintes techniques] Quels sont les besoins de la clientèle en termes de profil aromatique pour cette nouvelle gamme de boissons fonctionnelles ? *(Identifier les besoins de la clientèle en termes de profil aromatique pour cette nouvelle gamme de boissons fonctionnelles pour faciliter la formulation.)*

**Nordic Food Industries**
- [Objectifs du client] Quels sont les besoins spécifiques que vous rencontrez actuellement dans votre production ? *(Identifier les besoins spécifiques de la clientèle pour orienter la recherche future.)*
- [Contraintes techniques] Quelles sont les contraintes techniques et budgétaires que vous rencontrez actuellement dans votre production ? *(Identifier les contraintes techniques et budgétaires pour évaluer la faisabilité des nouvelles formulations.)*
- [Objectifs du client] Quels sont les objectifs de votre projet actuel sur la sauce crémeuse ? *(Identifier les objectifs de la clientèle pour orienter la recherche future.)*

**Alimenta Distribution**
- [Besoin réel] Quelles sont les principales tendances de consommation observées dans le secteur alimentaire ces derniers mois ? *(Identifier les tendances de consommation qui pourraient influencer la demande potentielle de nouvelles références aromatiques pour une marque de distributeur.)*
- [Contraintes techniques] Quelle est la demande actuelle de produits aromatisés dans le secteur alimentaire, et comment cela pourrait-il influencer la stratégie de distribution de notre marque ? *(Vérifier si la demande actuelle de produits aromatisés est suffisante pour soutenir la création d'une nouvelle référence aromatique.)*

**PepsiCo**
- [Objectifs du client] Quels sont les objectifs du client dans le domaine de la réduction du sucre et du sel? *(Rechercher des informations sur les objectifs de réduction du sucre et du sel de la clientèle pour évaluer la faisabilité de la réduction du sucre sur une gamme de boissons et la demande d'étude sur la réduction du sel.)*
- [Besoin réel] Quels sont les besoins réels du client concernant la réduction du sucre et du sel? *(Rechercher des informations sur les besoins réels du client concernant la réduction du sucre et du sel pour évaluer la faisabilité de la réduction du sucre sur une gamme de boissons et la demande d'étude sur la réduction du sel.)*
- [Contraintes techniques] Quelles sont les contraintes techniques du client concernant la réduction du sucre et du sel? *(Rechercher des informations sur les contraintes techniques du client concernant la réduction du sucre et du sel pour évaluer la faisabilité de la réduction du sucre sur une gamme de boissons et la demande d'étude sur la réduction du sel.)*

**Danone**
- [Objectifs du client] Quels sont les produits laitiers que vous souhaitez que je propose pour une alternative végétale ? *(Identifier les produits laitiers que la clientèle souhaite que je propose pour une alternative végétale.)*
- [Contraintes techniques] Quels sont les critères que vous utilisez pour identifier les alternatives végétales ? *(Rappeler les critères utilisés pour identifier les alternatives végétales.)*
- [Besoin réel] Quels sont les besoins spécifiques que vous avez pour une alternative végétale ? *(Rappeler les besoins spécifiques que la clientèle a pour une alternative végétale.)*

**Nestlé**
- [Objectifs du client] Quels sont les besoins spécifiques de la clientèle de Nestlé dans le domaine de la nutrition ? *(Identifier les besoins spécifiques de la clientèle de Nestlé pour le domaine de la nutrition.)*
- [Besoin réel] Quels profils de goût sont actuellement utilisés pour les produits de Nestlé, et comment peuvent-ils être adaptés pour une gamme de barres protéinées ? *(Identifier les profils de goût actuellement utilisés et comprendre comment ils peuvent être adaptés pour une gamme de barres protéinées.)*
- [Contraintes techniques] Quelles sont les contraintes techniques de la formulation actuellement à confirmer pour la boisson nutritionnelle ? *(Rechercher les contraintes techniques de la formulation actuellement à confirmer pour la boisson nutritionnelle.)*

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
