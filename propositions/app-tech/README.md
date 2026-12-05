# Corrections proposées pour l'application de Tech (dépôt `app-hackathon`)

Proposition d'Ossama, préparée le 28/11/2026 sur la branche `develop` de Tech (dernier commit du 13/11), **à discuter en groupe avant d'être appliquée**. Rien n'a été envoyé sur le dépôt de Tech : tout est dans le fichier `corrections-app-tech.patch`, un commit prêt à appliquer.

## Ce que change le correctif

| Problème (voir `docs/`) | Fichier | Correction |
|---|---|---|
| 3. 10 noms de personnes dans l'application (`DICTIONNAIRE_DONNEES.md`, section 6) | `web/data/json/clients.json` | Rôles anonymes « KAM A (fictif) » … « KAM J (fictif) ». Une même personne garde la même lettre : le portefeuille de chaque commercial reste lisible |
| 5. Tech et Data n'utilisent pas les mêmes valeurs (`DICTIONNAIRE_DONNEES.md`, section 6) | `web/lib/correspondance-data.ts` (nouveau) | Correspondance entre les codes de la Data (API v2) et les valeurs de l'application : statuts, priorités, niveaux, nature, dates, identifiants, compteurs. Il n'est branché nulle part : il servira le jour où l'application lira l'API v2 |

La correspondance des rôles est la même que dans `Data_intelligence` : Thomas Leroy devient KAM A, Marie Curie KAM B, Marc Lelièvre KAM C, Claire Moreau KAM D, Pierre Martin KAM E, Sophie Bernard KAM F, David Simon KAM G, Élodie Roux KAM H, Nicolas Faure KAM I, Julie Gauthier KAM J.

## Vérification

- Le champ `account_manager` est seulement affiché tel quel, à 3 endroits (portefeuille, grille des clients, fiche client) : un rôle s'affiche sans rien casser.
- `correspondance-data.ts` passe la vérification TypeScript stricte avec les réglages de l'application (`tsc`, mode `strict`). 10 conversions vérifiées, par exemple `to_qualify` → `a_qualifier`, `2026-11-05` → `05/11/2026`, `C-01` → `1`.
- Le correctif s'applique sans conflit sur `develop` (vérifié le 28/11/2026).

## Point vérifié sans correction nécessaire

**Risque d'affichage d'un message comme du HTML** (problème 8) : l'application n'utilise jamais `dangerouslySetInnerHTML` ni `innerHTML`. React affiche tout texte comme du texte : un script tapé par quelqu'un ne serait pas exécuté. À garder ainsi quand l'application lira les messages de l'API.

## Comment l'appliquer, si le groupe est d'accord

Dans le dépôt `app-hackathon`, avec Git Bash :

```
git checkout develop
git checkout -b corrections-data
git am chemin/vers/corrections-app-tech.patch
```

## À valider avec Kevin

- `STATUT_RELATION` : « En négociation » (application) n'existe pas côté Data, et « À développer » (Data) n'existe pas côté application.
- `TYPE_SOURCE` : l'application a « projet » et « historique » pour un seul code Data (`project_history`), et un seul « veille_marche » pour 4 types de sources de marché.
- La complexité « à confirmer » n'a pas d'équivalent dans l'application : le module renvoie `null` (inconnue).
