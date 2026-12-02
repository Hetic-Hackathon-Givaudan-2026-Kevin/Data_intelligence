# Évaluation de la route `/questions-client` sur 30 cas de référence

Généré par `python evaluer.py` le 30/11/2026 à 02:53. Modèle de génération : `qwen2.5:1.5b`. Embeddings : `nomic-embed-text`. Données fictives.

## Résultat global

**29/30 cas réussis.**

| Famille de cas | Nombre | Réussis | Critère de réussite |
|---|---|---|---|
| Recherche (base vectorielle) | 12 | 12 | La fiche du bon client arrive en 1re position (top 3 : 12/12) |
| Nom du client | 12 | 12 | Nom approximatif reconnu, nom inconnu ou ambigu refusé |
| Génération V2 | 6 | 5 | 3 questions du modèle valides (bon format, sans vocabulaire interne), sans nom d'un autre client, au moins 1 question ancrée dans la fiche |

Questions du modèle retenues : 17/18. Les questions écartées (mal formées ou au vocabulaire interne) sont remplacées par des questions préparées.

Durée de génération V2 : médiane 31 s, maximum 41 s.

## Comparaison V1 / V2 (format respecté)

| Version | Méthode | Format respecté | Durée médiane |
|---|---|---|---|
| V1 | Prompt seul, JSON libre, lecture stricte | 0/6 | 14 s |
| V2 | Schéma JSON imposé à Ollama + lecture tolérante | 5/6 | 31 s |

## Détail : génération

| Client | Source | Questions du modèle | Catégories distinctes | Sans fuite | Questions ancrées | Durée | Réussi |
|---|---|---|---|---|---|---|---|
| Maison Nova Drinks | modele | 3/3 | 2/3 | ✅ | 3/3 | 41 s | ✅ |
| Nordic Food Industries | modele | 3/3 | 3/3 | ✅ | 3/3 | 32 s | ✅ |
| Alimenta Distribution | modele | 3/3 | 3/3 | ✅ | 3/3 | 29 s | ✅ |
| PepsiCo | mixte | 2/3 | 3/3 | ✅ | 3/3 | 38 s | ❌ |
| Danone | modele | 3/3 | 3/3 | ✅ | 3/3 | 27 s | ✅ |
| Nestlé | modele | 3/3 | 2/3 | ✅ | 3/3 | 31 s | ✅ |

### Questions générées par le modèle (à relire par un humain)

**Maison Nova Drinks**
- [Objectifs du client] Quels sont les objectifs spécifiques de la nouvelle gamme de boissons fonctionnelles que vous souhaitez explorer ? *(Identifier les besoins spécifiques de la clientèle pour une nouvelle gamme de boissons fonctionnelles.)*
- [Contraintes techniques] Quels sont les contraintes techniques et budgétaires liées à la formulation de cette nouvelle gamme ? *(Déterminer les limites techniques et budgétaires pour la réalisation de la nouvelle gamme.)*
- [Objectifs du client] Quels sont les projets existants et leur évolution dans le portefeuille de produits de votre client ? *(Vérifier l'intérêt du client pour une extension de la gamme actuelle.)*

**Nordic Food Industries**
- [Objectifs du client] Quels sont les besoins spécifiques que vous avez identifiés pour le développement d'une nouvelle formulation végétale ? *(Identifier les besoins spécifiques pour la nouvelle formulation végétale.)*
- [Besoin réel] Quel est le potentiel de cette nouvelle formulation végétale pour améliorer les performances de produits existants ? *(Identifier le potentiel de l'amélioration de la texture d'un produit existant.)*
- [Contraintes budgétaires] Quelles sont les contraintes budgétaires que vous avez identifiées pour ce projet ? *(Identifier les contraintes budgétaires pour le développement de la nouvelle formulation végétale.)*

**Alimenta Distribution**
- [Besoin réel] Quelles sont les principales tendances de consommation observées dans le secteur alimentaire actuellement ? *(Identifier les tendances de consommation qui pourraient influencer la demande de nouvelles références aromatiques pour une marque de distributeur.)*
- [Contraintes techniques] Quelles sont les contraintes techniques et budgétaires spécifiques à ce projet de nouvelle référence aromatique pour une marque de distributeur ? *(Vérifier les limites techniques et budgétaires de l'opportunité pour déterminer si elle est réalisable et rentable.)*
- [Objectifs du client] Quelles sont les projections de marché et les objectifs de vente pour cette marque de distributeur ? *(Vérifier si la demande potentielle est suffisante pour justifier le développement d'une nouvelle référence aromatique.)*

**PepsiCo**
- [Objectifs du client] Quels sont les objectifs du client pour la réduction du sucre dans la gamme de boissons ? *(Identifier les objectifs de réduction de sucre et les contraintes de goût pour évaluer la faisabilité de la réduction.)*
- [Besoin réel] Quelles sont les hypothèses à vérifier concernant la tendance aux saveurs saisonnières sur le marché ? *(Vérifier si la demande d'étude sur la réduction du sel a été motivée par une tendance aux saveurs saisonnières observée sur le marché.)*

**Danone**
- [Objectifs du client] Quels sont les produits laitiers que vous envisagez d'élargir à l'avenir ? *(Identifier les produits laitiers actuels et futurs que le client envisage d'élargir.)*
- [Besoin réel] Quels sont les profils aromatiques actuels que vous utilisez pour vos produits laitiers ? *(Identifier les profils aromatiques actuels utilisés pour les produits laitiers pour évaluer la pertinence d'une alternative végétale.)*
- [Contraintes techniques] Quelles sont les alternatives végétales que vous envisagez d'élargir à l'avenir ? *(Identifier les alternatives végétales envisagées pour évaluer leur pertinence et leur faisabilité.)*

**Nestlé**
- [Objectifs du client] Quels sont les besoins spécifiques de Nestlé dans la formulation de la boisson nutritionnelle pour masquer l'amertume des protéines ? *(Identifier les besoins spécifiques de Nestlé dans la formulation de la boisson nutritionnelle pour masquer l'amertume des protéines.)*
- [Contraintes techniques] Quels sont les contraintes techniques de la formulation de la boisson nutritionnelle qui nécessitent une confirmation ? *(Identifier les contraintes techniques de la formulation de la boisson nutritionnelle qui nécessitent une confirmation.)*
- [Objectifs du client] Quels sont les intérêts potentiels pour de nouveaux goûts exprimés en suivi de projet ? *(Identifier les intérêts potentiels pour de nouveaux goûts exprimés en suivi de projet.)*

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
