# Dictionnaire de données – Opportunity Radar (G03)

## Modèle GOR V3

Ossama · 02/12/2026. Établi à partir des fichiers de `app-hackathon/web/data/gor` (jeu GOR, branche locale d'app-hackathon), de leur `LISEZMOI.md`, des valeurs fermées de `web/scripts/gor/referentiels.mjs` et des règles de `web/scripts/gor/regles.mjs`. C'est le livrable « dictionnaire de données avec types, formats, règles de qualité et valeurs fermées » de DATA V3 §9 (point 4).

Une ligne par champ réellement présent dans les fichiers. Les exemples sont pris dans les fichiers. Toutes les lignes ont `is_simulated = true` : données fictives.

### Lire cette partie

- **Type :** texte, nombre, date (AAAA-MM-JJ), booléen, liste, objet.
- **Obligatoire :** « oui » quand DATA V3 l'exige : contrôles recopiés du PDF dans `data/gor/controle_data_v3.py`, avec le numéro de section. « Oui si … » pour une obligation qui dépend d'un statut. Sinon « non précisé ». Les champs marqués **(§8)** font partie du modèle de projet de DATA V3 §8, qui ne dit pas lesquels sont obligatoires.
- **Valeurs fermées :** reprises de `referentiels.mjs` et contrôlées par `check-gor.mjs`. « — » s'il n'y a pas de liste fermée.
- **Demain :** le système qui fournirait la donnée en production, d'après le champ `source_system` des fichiers (`SALESFORCE` pour les comptes et les contacts, `PEGASUS` pour les projets, `EXTERNAL` pour les preuves de signal). « Calculé par GOR » : rien à importer. `ATLAS` est dans la liste des systèmes, mais aucune ligne ne l'utilise.
- **Proposition de l'équipe (non fixée par DATA V3) :** valeur ou seuil choisi par la Data parce que le document ne le fixe pas (`LISEZMOI.md`, « Questions pour le Product »). À faire valider.
- **Personnel :** « oui » si le champ décrit ou identifie une personne (`RGPD.md`, section 1, « Données GOR »).

### Account (`accounts.json`, 30 lignes)

Un compte : client, prospect ou distributeur. 10 comptes de DATA V3 §1.3 (ACC-001 à ACC-010), plus les 20 comptes existants de l'app (ACC-011 à ACC-030).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `account_id` | Identifiant du compte | texte | `ACC-001` | non précisé | — | Unique. ACC-011 à ACC-030 : comptes existants renumérotés | Salesforce | non |
| `account_name` | Nom de l'entreprise | texte | FreshWave Beverages | non précisé | — | Unique dans le jeu | Salesforce | non |
| `account_type` | Client, prospect ou distributeur | texte | `CUSTOMER` | oui (§1.2) | `CUSTOMER`, `PROSPECT`, `DISTRIBUTOR` | `PROSPECT` si et seulement si `account_situation = KNOWN_PROSPECT` | Salesforce | non |
| `account_situation` | Situation commerciale du compte | texte | `SUCCESSFUL_PROJECT_CUSTOMER` | oui (§1.2) | `ACTIVE_CUSTOMER`, `SUCCESSFUL_PROJECT_CUSTOMER`, `BLOCKED_PROJECT_CUSTOMER`, `DORMANT_CUSTOMER`, `KNOWN_PROSPECT` | Prouvée par les projets : « réussi » exige un projet `SUCCESSFUL`, « bloqué » un projet `BLOCKED` ; un client dormant n'a pas une relation `ACTIVE`. `STRATEGIC_CUSTOMER` est interdit (§4) : « client stratégique » devient `ACTIVE_CUSTOMER` | Salesforce, contrôlé par GOR | non |
| `relationship_status` | État de la relation | texte | `ACTIVE` | oui (§1.2) | `ACTIVE`, `INACTIVE`, `ON_HOLD`, `NEW` | — | Salesforce | non |
| `industry` | Secteur | texte | `Beverages` | oui (§1.2) | `Beverages`, `Food`, `Animal Nutrition`, `Fine Fragrance`, `Personal Care`, `Home Care` | Les secteurs en français des 20 comptes existants sont ramenés à ces 6 valeurs (`INDUSTRY_BY_SECTOR`) pour que le rapprochement compare des valeurs identiques | Salesforce | non |
| `sub_industry` | Sous-secteur | texte | Functional drinks | non précisé | — | Pour les comptes existants : le secteur d'origine, en français | Salesforce | non |
| `country` | Pays | texte | France | non précisé | — | En français | Salesforce | non |
| `commercial_region` | Région commerciale | texte | Western Europe | non précisé | — | — | Salesforce | non |
| `business_description` | Activité de l'entreprise | texte | Fabricant de boissons fonctionnelles et de boissons fruitées | non précisé | — | Rempli pour les 10 comptes DATA V3 (10/30) | Salesforce | non |
| `product_categories` | Catégories de produits | liste de textes | `["Functional drinks", "fruit beverages"]` | non précisé | — | 10/30 remplis | Salesforce | non |
| `project_history` | Résumé de l'historique des projets | texte | Un projet réussi de réduction du sucre dans une boisson fruitée | non précisé | — | 1/30 rempli | Salesforce | non |
| `known_need` | Besoin connu du client | texte | (vide partout) | non précisé | — | Jamais rempli pour un prospect : aucun besoin non confirmé (§10.6) | Salesforce | non |
| `account_owner_id` | Identifiant du commercial propriétaire du compte | texte | `USER-002` | oui (§1.2) | — | Sert aux droits : brief, contacts et décision réservés à ce commercial (§7.4) | Salesforce | oui (identifie un salarié) |
| `account_owner_name` | Nom du commercial propriétaire | texte | Thomas Bernard ; « KAM A (fictif) » pour les comptes existants | non précisé | — | À garder seulement si l'interface en a besoin (`RGPD.md`, écart 8) | Salesforce | oui |
| `gor_role` | Rôle du compte dans le jeu de référence | texte | `SOURCE_ACCOUNT` | non précisé | `SOURCE_ACCOUNT`, `TARGET_ACCOUNT`, `PROSPECT_TARGET`, `REACTIVATION_TARGET`, `ADDITIONAL_TARGET` (peut être vide) | Rempli pour les 10 comptes DATA V3 seulement (§1.3) | Propre au jeu de démo | non |
| `source_system` | Système d'origine | texte | `SALESFORCE` | non précisé | `SALESFORCE`, `PEGASUS`, `ATLAS` (**proposition de l'équipe, non fixée par DATA V3**) | — | — | non |
| `source_record_id` | Identifiant dans le système d'origine | texte | `1` | non précisé | — | Rempli pour les 20 comptes existants : identifiant d'origine dans l'app (20/30) | Salesforce | non |
| `last_updated_at` | Dernière mise à jour | date | 2026-11-05 | non précisé | — | 20/30 remplis | Salesforce | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` (demande du Product, `LISEZMOI.md`) | — | non |

### Contact (`contacts.json`, 10 lignes)

Une personne chez le client (DATA V3 §7.3). Chaque ligne décrit une personne fictive.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `contact_id` | Identifiant du contact | texte | `CON-001` | oui (§7.1) | — | Unique | Salesforce | oui |
| `account_id` | Compte du contact | texte | `ACC-001` | oui (§7.1) | — | Doit exister dans `accounts.json` | Salesforce | non |
| `first_name` | Prénom | texte | Alice | oui (§7.1) | — | — | Salesforce | oui |
| `last_name` | Nom | texte | Morel | oui (§7.1) | — | — | Salesforce | oui |
| `job_title` | Fonction | texte | R&D Manager | non précisé | — | — | Salesforce | oui |
| `department` | Service | texte | (vide partout) | non précisé | — | — | Salesforce | oui |
| `business_email` | E-mail professionnel | texte | (vide partout) | non précisé | — | Vide partout : minimisation (`RGPD.md`) | Salesforce | oui |
| `business_phone` | Téléphone professionnel | texte | (vide partout) | non précisé | — | Vide partout : minimisation | Salesforce | oui |
| `role_in_project` | Rôle dans le projet | texte | `TECHNICAL_CONTACT` | non précisé | `DECISION_MAKER`, `PROJECT_MANAGER`, `TECHNICAL_CONTACT`, `R_AND_D_CONTACT`, `MARKETING_CONTACT`, `PROCUREMENT_CONTACT`, `OTHER`, `UNKNOWN` (§7.2) | — | Salesforce | oui |
| `is_active` | Le contact est toujours en poste | booléen | `true` | oui (§7.1) | — | Un contact inactif n'est jamais montré ni cité dans un brief (§7.4) | Salesforce | oui |
| `is_authorized_for_user` | Le commercial a le droit de voir ce contact | booléen | `true` | oui (§7.1) | — | Même règle que `is_active` | Salesforce | oui |
| `source_system` | Système d'origine | texte | `SALESFORCE` | oui (§7.1) | `SALESFORCE`, `PEGASUS`, `ATLAS` (**proposition de l'équipe, non fixée par DATA V3**) | — | — | non |
| `source_record_id` | Identifiant dans le système d'origine | texte | (vide partout) | non précisé | — | — | Salesforce | non |
| `last_updated_at` | Dernière mise à jour | date | 2026-12-02 | oui (§7.1) | — | Absent du tableau §7.3 : l'équipe a mis la date du document (`LISEZMOI.md`, question 7) | Salesforce | non |
| `access_scope` | Qui peut voir le contact | texte | `OWNER_PORTFOLIO` | oui (§7.1) | `OWNER_PORTFOLIO` (**proposition de l'équipe, non fixée par DATA V3**) | Le portefeuille du commercial propriétaire du compte | Salesforce | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Project (`projects.json`, 46 lignes)

Un projet déjà engagé avec un compte. 6 projets de DATA V3, plus les 40 projets existants (`IN_PROGRESS`, sans besoin, problème ni solution : ils ne sont jamais rapprochés, et c'est voulu).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `project_id` (§8) | Identifiant du projet | texte | `PRJ-001` | non précisé | — | Unique | Pegasus | non |
| `account_id` (§8) | Compte du projet | texte | `ACC-001` | non précisé | — | Doit exister dans `accounts.json` | Pegasus | non |
| `project_name` (§8) | Nom du projet | texte | Sugar Reduction — Fruit Drink | non précisé | — | — | Pegasus | non |
| `project_category` | Type de besoin du projet | texte | Sugar reduction | non précisé | — | 6/46 remplis. Deux projets de même `project_category` ont « le même besoin » (dimension `SIMILAR_NEED`, `matchingDimensions`) | Pegasus | non |
| `industry` (§8) | Secteur | texte | `Beverages` | non précisé | Mêmes 6 secteurs que `Account.industry` | Égal au secteur du compte (§8) | Pegasus | non |
| `product_category` (§8) | Type de produit | texte | Functional drinks | non précisé | — | 6/46 remplis. Dimension `SIMILAR_PRODUCT_CATEGORY` | Pegasus | non |
| `customer_need` (§8) | Besoin du client | texte | Réduire la teneur en sucre sans dégrader le profil gustatif | non précisé | — | 6/46 remplis. Jamais rempli pour un prospect (§10.6) | Pegasus | non |
| `initial_problem` (§8) | Problème de départ | texte | La réduction du sucre entraînait une perte de rondeur et d'intensité aromatique | non précisé | — | Des mots de goût (« goût », « gustati », « aromatique », « saveur », « appétence ») dans ce champ ou dans `current_blocker` des deux projets donnent la dimension `SIMILAR_PROBLEM` | Pegasus | non |
| `technical_constraint` (§8) | Contrainte technique | texte | Maintenir le profil sensoriel | non précisé | — | 1/46 rempli | Pegasus | non |
| `solution_category` (§8) | Type de solution apportée | texte | Flavour modulation | non précisé | — | Dimension `SIMILAR_SOLUTION` si cette solution traite le blocage du projet cible. Table « solution ↔ blocage » : proposition Data, à valider par les experts (`LISEZMOI.md`, question 5) | Pegasus | non |
| `developed_expertise` (§8) | Savoir-faire développé | texte | Rééquilibrage aromatique et compensation de la perte de perception sucrée | non précisé | — | — | Pegasus | non |
| `project_status` (§8) | Statut métier du projet | texte | `SUCCESSFUL` | non précisé | `INITIATED`, `IN_PROGRESS`, `BLOCKED`, `SUSPENDED`, `SUCCESSFUL`, `FAILED`, `CANCELLED`, `CLOSED` (§3.1) | Ne change jamais avec l'inactivité seule. Un projet ouvert (`INITIATED`, `IN_PROGRESS`, `BLOCKED`, `SUSPENDED`) n'a pas de date de fin | Pegasus | non |
| `current_blocker` | Blocage ou motif de pause | texte | Profil gustatif jugé insuffisant lors des tests | oui si `BLOCKED` ou `SUSPENDED` (§3.2) | — | — | Pegasus | non |
| `blocker_category` | Catégorie du blocage | texte | `SENSORY_PERFORMANCE` | oui si `BLOCKED` (§3.2, §10.5) | `SENSORY_PERFORMANCE`, `TECHNICAL_FEASIBILITY`, `COST_CONSTRAINT`, `REGULATORY_CONSTRAINT`, `CUSTOMER_VALIDATION`, `RESOURCE_CONSTRAINT`, `CUSTOMER_PRIORITY`, `MISSING_INFORMATION`, `OTHER` (peut être vide) | — | Pegasus | non |
| `project_outcome` (§8) | Résultat obtenu | texte | Solution validée par le client et projet commercialisé | oui si `SUCCESSFUL` (§3.2) | — | — | Pegasus | non |
| `outcome_evidence_id` (§8) | Preuve du résultat | texte | `DOC-PRJ-001` | oui si `SUCCESSFUL` (§3.2, §10.4) | — | Doit exister dans `evidence.json`. Un projet ne sert de référence que si cette preuve est `VALIDATED` (`provenOutcome`) | Pegasus | non |
| `project_start_date` (§8) | Date de début | date | 2025-02-10 | non précisé | — | — | Pegasus | non |
| `project_end_date` (§8) | Date de fin | date | 2025-09-30 | oui si `SUCCESSFUL` (§3.2) | — | Après la date de début ; vide pour un projet ouvert | Pegasus | non |
| `last_activity_at` (§8) | Dernière activité métier | date | 2025-09-30 | non précisé | — | 4/46 remplis. Une activité métier, jamais une date de synchronisation | Pegasus | non |
| `activity_status` | Activité du projet | texte | `DORMANT` | non précisé | `ACTIVE`, `INACTIVE`, `DORMANT` (peut être vide) | Calculé depuis `last_activity_at` à la date de calcul (2026-12-02) : moins de 90 jours `ACTIVE`, de 90 à 179 `INACTIVE`, 180 et plus `DORMANT` (§3.2). Vide si `last_activity_at` est vide : pas de valeur « inconnue » (`LISEZMOI.md`, question 8) | Calculé par GOR | non |
| `last_known_project_stage` | Dernière étape connue | texte | `CUSTOMER_VALIDATION` | non précisé | — | 1/46 rempli | Pegasus | non |
| `last_updated_at` | Dernière mise à jour | date | 2025-10-05 | non précisé | — | 2/46 remplis | Pegasus | non |
| `project_owner_id` | Responsable du projet chez Givaudan | texte | `USER-002` | non précisé | — | 3/46 remplis | Pegasus | oui (identifie un salarié) |
| `gor_expected_action` | Action que GOR doit proposer (jeu de référence) | texte | Identifier une référence Givaudan comparable et proposer une piste de résolution… | non précisé | — | 1/46 rempli | Propre au jeu de démo | non |
| `source_system` (§8) | Système d'origine | texte | `PEGASUS` | non précisé | `SALESFORCE`, `PEGASUS`, `ATLAS` (**proposition de l'équipe, non fixée par DATA V3**) | — | — | non |
| `source_record_id` (§8) | Identifiant dans Pegasus | texte | `PEG-001` | non précisé | — | PEG-002 à PEG-008 inventés sur le modèle de PEG-001 (`LISEZMOI.md`, question 10) | Pegasus | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Signal (`signals.json`, 3 lignes)

Un fait public daté sur une entreprise (DATA V3 §5).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `signal_id` | Identifiant du signal | texte | `SIG-003` | oui (§5.2) | — | Unique | Source externe | non |
| `account_id` | Compte concerné | texte | `ACC-003` | non précisé | — | Doit exister dans `accounts.json` | Calculé par GOR (rattachement) | non |
| `signal_type` | Type d'événement | texte | `PRODUCT_LAUNCH` | oui (§5.2) | `PRODUCT_LAUNCH`, `COMPANY_STRATEGY`, `ACQUISITION`, `NEW_MARKET_ENTRY`, `REGULATORY_CHANGE`, `NEW_PRODUCT_CATEGORY`, `COMPANY_EXPANSION`, `OTHER` (§5.1) | Donne la fenêtre de fraîcheur : 90 jours (`PRODUCT_LAUNCH`, `OTHER`), 120 (`NEW_PRODUCT_CATEGORY`), 180 (`COMPANY_STRATEGY`, `ACQUISITION`, `NEW_MARKET_ENTRY`, `COMPANY_EXPANSION`), 365 (`REGULATORY_CHANGE`) | Source externe | non |
| `signal_title` | Titre | texte | Annonce d'une nouvelle collection de parfums | oui (§5.2) | — | Affiché tel quel : l'écran doit l'afficher comme du texte (`SECURITE_LLM.md`, test 8) | Source externe | non |
| `signal_description` | Description | texte | La marque communique publiquement sur le lancement d'une nouvelle collection premium | oui (§5.2) | — | Même règle d'affichage | Source externe | non |
| `source_name` | Nom de la source | texte | Site officiel de l'entreprise | oui (§5.2, §10.7) | — | — | Source externe | non |
| `source_url` | Adresse de la source | texte | (vide partout) | oui (§5.2, §10.7) | — | Écart du contrôle pour les 3 signaux (`CONTROLE_DATA_V3.md`). Un signal sans source vérifiable ne peut pas soutenir seul une recommandation (spec GOR V3 §8.5) | Source externe | non |
| `published_at` | Date de publication | date | 2026-11-20 | oui (§5.2, §10.7) | — | L'âge du signal se mesure sur cette date, pas sur `collected_at` (§5.3) | Source externe | non |
| `collected_at` | Date de collecte | date | 2026-11-21 | oui (§5.2) | — | Pas avant `published_at` | Calculé par GOR (collecte) | non |
| `validated_at` | Date de validation | date | (vide partout) | oui (§5.2) | — | Vide alors que `signal_status = VALIDATED` : signalé par le contrôle (`LISEZMOI.md`, question 6) | Calculé par GOR (validation) | non |
| `signal_status` | Statut du signal | texte | `VALIDATED` | non précisé | `VALIDATED` (seule valeur du jeu de référence §1.3) | — | Calculé par GOR (validation) | non |
| `source_reliability` | Fiabilité de la source | texte | `HIGH` | oui (§5.2) | `HIGH`, `MEDIUM`, `LOW` (§6.6) | — | Source externe | non |
| `freshness_status` | Fraîcheur | texte | `FRESH` | oui (§5.2) | `FRESH`, `AGING`, `EXPIRED`, `UNKNOWN` (§6.7) | Calculé à la date de calcul : `UNKNOWN` sans `published_at` ; `EXPIRED` au-delà de la fenêtre ; `AGING` au-delà de 75 % de la fenêtre, soit dès 68 jours pour un `PRODUCT_LAUNCH` (**seuil de 75 % : proposition de l'équipe, non fixée par DATA V3**) ; sinon `FRESH` | Calculé par GOR | non |
| `is_notifiable` | Le signal peut être notifié | booléen | `true` | oui (§5.2) | — | Calculé : `VALIDATED`, `FRESH` ou `AGING`, pas un doublon (même compte, même type, même titre normalisé, même date de publication) et pas déjà notifié (`prepareSignals`) | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Evidence (`evidence.json`, 9 lignes)

Une preuve : l'extrait d'un système source qui appuie une phrase factuelle (spec GOR V3 §9.3, DATA V3 §9.1). Préfixes : `DOC-PRJ` (résultat d'un projet), `EV-BLK-PRJ` (blocage), `EV-SIG` (signal).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `evidence_id` | Identifiant de la preuve | texte | `DOC-PRJ-001` | non précisé | — | Unique | Calculé par GOR | non |
| `account_id` | Compte concerné | texte | `ACC-001` | non précisé | — | Doit exister dans `accounts.json` | Calculé par GOR | non |
| `project_id` | Projet d'où vient la preuve | texte | `PRJ-001` | non précisé | — | 6/9 remplis ; vide pour une preuve de signal | Calculé par GOR | non |
| `signal_id` | Signal d'où vient la preuve | texte | `SIG-003` | non précisé | — | 3/9 remplis ; vide pour une preuve de projet | Calculé par GOR | non |
| `source_system` | Système d'origine | texte | `PEGASUS` | oui (§9.1) | — (`PEGASUS` et `EXTERNAL` dans le jeu) | — | Pegasus ou source externe | non |
| `source_object` | Type d'objet dans le système d'origine | texte | `Project` | non précisé | — (`Project` et `ExternalSignal` dans le jeu) | — | Pegasus ou source externe | non |
| `source_record_id` | Identifiant de l'enregistrement d'origine | texte | `PEG-001` | oui (§9.1), ou `source_url` | — | — | Pegasus ou source externe | non |
| `source_field` | Champ d'origine | texte | `outcome_evidence` | oui (§9.1) | — (`outcome_evidence`, `current_blocker`, `signal_title` dans le jeu) | — | Pegasus ou source externe | non |
| `excerpt_or_reference` | Extrait ou référence | texte | Validation client et passage en production | non précisé | — | Aucun nom de personne dans le jeu | Pegasus ou source externe | non |
| `observed_at` | Date de l'information | date | 2025-09-30 | non précisé | — | Pour un projet réussi : la date de fin du projet, faute de date de validation (`LISEZMOI.md`, question 4) | Pegasus ou source externe | non |
| `retrieved_at` | Date de récupération | date | 2026-12-02 | non précisé | — | — | Calculé par GOR | non |
| `source_url` | Adresse de la source | texte | (vide partout) | oui (§9.1), ou `source_record_id` | — | — | Source externe | non |
| `validation_status` | Statut de validation | texte | `VALIDATED` | non précisé | `TO_VALIDATE`, `VALIDATED`, `REJECTED` (**proposition de l'équipe, non fixée par DATA V3**) | Une preuve de résultat doit être `VALIDATED` pour qu'un projet serve de référence | Calculé par GOR | non |
| `source_reliability` | Fiabilité | texte | `HIGH` | non précisé | `HIGH`, `MEDIUM`, `LOW` | — | Pegasus ou source externe | non |
| `freshness_status` | Fraîcheur (preuves de signal) | texte | `FRESH` | non précisé | `FRESH`, `AGING`, `EXPIRED`, `UNKNOWN` | 3/9 remplis : celle du signal | Calculé par GOR | non |
| `access_policy` | Qui peut voir la preuve | texte | `OWNER_PORTFOLIO` | non précisé | `OWNER_PORTFOLIO` (**proposition de l'équipe, non fixée par DATA V3**) | Le portefeuille du commercial propriétaire du compte | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### ProjectRelation (`project_relations.json`, 5 lignes)

Un rapprochement entre un projet réussi et un projet ouvert d'un autre compte (DATA V3 §8). Produit par `buildRelations` (`regles.mjs`).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `relation_id` | Identifiant de la relation | texte | `REL-001` | non précisé | — | Unique | Calculé par GOR | non |
| `source_project_id` | Projet réussi de référence | texte | `PRJ-001` | non précisé | — | `SUCCESSFUL` avec une preuve de résultat `VALIDATED` | Calculé par GOR | non |
| `target_project_id` | Projet ouvert rapproché | texte | `PRJ-002` | non précisé | — | Statut `INITIATED`, `IN_PROGRESS` ou `BLOCKED`, sur un autre compte que le projet source | Calculé par GOR | non |
| `relation_type` | Type de relation | texte | `SUCCESSFUL_REFERENCE_FOR` | non précisé | `SIMILAR_NEED`, `SIMILAR_PROBLEM`, `SIMILAR_SOLUTION`, `SIMILAR_PRODUCT_CATEGORY`, `SUCCESSFUL_REFERENCE_FOR`, `POTENTIAL_RECOVERY_REFERENCE` (§8.1) | `SUCCESSFUL_REFERENCE_FOR` exige le même besoin ; `POTENTIAL_RECOVERY_REFERENCE` exige un projet cible `BLOCKED` et un problème ou une solution proche | Calculé par GOR | non |
| `matching_dimensions` | Points communs entre les deux projets | liste de textes | `["SAME_INDUSTRY", "SIMILAR_PRODUCT_CATEGORY", "SIMILAR_NEED", "SIMILAR_PROBLEM", "SIMILAR_SOLUTION"]` | non précisé | Codes de `regles.mjs` : `SAME_INDUSTRY`, `SIMILAR_PRODUCT_CATEGORY`, `SIMILAR_NEED`, `SIMILAR_PROBLEM`, `SIMILAR_SOLUTION` | Au moins 2 points communs, dont obligatoirement le besoin ou le problème : le secteur seul ne suffit jamais (§8.1). Seuil passé de 3 à 2 (`LISEZMOI.md`) | Calculé par GOR | non |
| `matching_score` | Part des points communs | nombre | `1` | non précisé | — | Nombre de points communs divisé par 5, arrondi à 2 décimales | Calculé par GOR | non |
| `commercial_relevance` | Pertinence commerciale | texte | `HIGH` | non précisé | `HIGH`, `MEDIUM`, `LOW` | `HIGH` si au moins 4 points communs et projet cible `ACTIVE`, sinon `MEDIUM` | Calculé par GOR | non |
| `evidence_strength` | Force des preuves | texte | `HIGH` | non précisé | `HIGH`, `MEDIUM`, `LOW` | `HIGH` si la preuve de résultat est de fiabilité `HIGH` et qu'il y a au moins 4 points communs, sinon `MEDIUM` | Calculé par GOR | non |
| `explanation` | Explication en français | texte | Les deux projets ont 5 points communs : même secteur, même type de produit… | non précisé | — | Sans identifiant ni valeur technique (`check:gor` bloque sinon) | Calculé par GOR | non |
| `created_at` | Date de création | date | 2026-12-02 | non précisé | — | Date de calcul | Calculé par GOR | non |
| `validation_status` | Statut de validation de la relation | texte | `TO_VALIDATE` | non précisé | `TO_VALIDATE`, `VALIDATED`, `REJECTED` (**proposition de l'équipe, non fixée par DATA V3**, `LISEZMOI.md`, question 3) | Toujours `TO_VALIDATE` à la création | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Opportunity (`opportunities.json`, 6 lignes)

Une piste commerciale (spec GOR V3 §7.1, exemple §10.4). Produite par `buildOpportunities` (`regles.mjs`).

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `opportunity_id` | Identifiant de la piste | texte | `OPP-001` | non précisé | — | Unique | Calculé par GOR | non |
| `scenario_type` | Scénario | texte | `SUCCESS_REPLICATION` | non précisé | `SUCCESS_REPLICATION`, `BLOCKED_PROJECT_RECOVERY`, `SUSPENDED_PROJECT_REACTIVATION`, `PROSPECT_OPPORTUNITY`, `NEW_NEED_DETECTION` (§6.1) | — | Calculé par GOR | non |
| `commercial_objective` | Objectif commercial | texte | `REPLICATE_SUCCESS` | non précisé | `DEVELOP_EXISTING_ACCOUNT`, `REPLICATE_SUCCESS`, `UNBLOCK_PROJECT`, `REACTIVATE_ACCOUNT`, `CONVERT_PROSPECT`, `IDENTIFY_NEW_NEED`, `PREPARE_COMMERCIAL_ACTION` (§6) | — | Calculé par GOR | non |
| `title` | Titre lu par le commercial | texte | FreshWave Beverages a réussi un projet proche de celui de VitaSpring Drinks | non précisé | — | Français courant, sans identifiant ni valeur technique (`check:gor`) | Calculé par GOR | non |
| `summary` | Résumé | texte | FreshWave Beverages voulait réduire la teneur en sucre… | non précisé | — | Même règle | Calculé par GOR | non |
| `suggested_action` | Action proposée | texte | Proposer à VitaSpring Drinks une revue technique avec nos experts… | non précisé | — | Même règle | Calculé par GOR | non |
| `relation_ids` | Relations utilisées | liste de textes | `["REL-001"]` | non précisé | — | Doivent exister dans `project_relations.json` ; vide pour une piste sans rapprochement | Calculé par GOR | non |
| `project_ids` | Projets concernés | liste de textes | `["PRJ-001", "PRJ-002"]` | non précisé | — | Doivent exister dans `projects.json` | Calculé par GOR | non |
| `signal_ids` | Signaux concernés | liste de textes | `["SIG-003"]` | non précisé | — | Doivent exister dans `signals.json` | Calculé par GOR | non |
| `relevance` | Pertinence : `level` et `reasons` | objet | `{"level": "HIGH", "reasons": ["même secteur", …]}` | non précisé | `level` : `HIGH`, `MEDIUM`, `LOW` (§6.4) | `reasons` en français | Calculé par GOR | non |
| `evidence_strength` | Force des preuves : `level` et `reasons` | objet | `{"level": "HIGH", "reasons": ["Le client a validé le résultat du projet de référence", …]}` | non précisé | `level` : `HIGH`, `MEDIUM`, `LOW` (§6.5) | Au moins une preuve par piste (§9.1). Une piste ne doit pas reposer seulement sur un signal sans URL (spec GOR V3 §8.5) : OPP-004 ne la respecte pas (`TRACABILITE.md`, section 2) | Calculé par GOR | non |
| `limitations` | Limites à dire au commercial | liste de textes | `["Rien ne garantit que la même méthode marchera chez VitaSpring Drinks…"]` | non précisé | — | Une piste prospect rappelle toujours qu'une annonce publique ne prouve pas une intention d'achat | Calculé par GOR | non |
| `deduplication_key` | Clé anti-doublon | texte | `SUCCESS_REPLICATION\|PRJ-002` | non précisé | — | Une piste par projet cible et par scénario | Calculé par GOR | non |
| `created_at` | Date de création | date | 2026-12-02 | non précisé | — | Date de calcul | Calculé par GOR | non |
| `updated_at` | Date de mise à jour | date | 2026-12-02 | non précisé | — | — | Calculé par GOR | non |
| `lifecycle_status` | Statut de la piste | texte | `NEW` | non précisé | `NEW`, `VIEWED`, `IN_PROGRESS`, `ON_HOLD`, `REJECTED`, `CONVERTED` (§6.8) | `NEW` à la création. `CONVERTED` exige une référence d'action (`POST /gor/v1/opportunities/{id}/decision`, 422 sinon) | Calculé par GOR, puis décision du commercial | non |
| `rule_version` | Version des règles | texte | `gor-data-1.0` | non précisé | — | — | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

#### OpportunityAccount (`opportunity_accounts.json`, 6 lignes)

Le lien entre une piste et un compte visé.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `opportunity_id` | Piste | texte | `OPP-001` | non précisé | — | Doit exister dans `opportunities.json` | Calculé par GOR | non |
| `account_id` | Compte visé | texte | `ACC-002` | non précisé | — | Doit exister dans `accounts.json`. Son `account_owner_id` est le seul commercial qui voit le brief et qui peut décider | Calculé par GOR | non |
| `relevance_level` | Pertinence pour ce compte | texte | `HIGH` | non précisé | — (`HIGH`, `MEDIUM`, `LOW` dans le jeu) | — | Calculé par GOR | non |
| `match_reason` | Raison du rapprochement, en français | texte | Les deux projets ont 5 points communs… | non précisé | — | — | Calculé par GOR | non |
| `evidence_ids` | Preuves pour ce compte | liste de textes | `["DOC-PRJ-001", "EV-BLK-PRJ-002"]` | non précisé | — | Doivent exister dans `evidence.json` (§9.1) | Calculé par GOR | non |
| `account_situation` | Situation du compte | texte | `BLOCKED_PROJECT_CUSTOMER` | non précisé | Mêmes valeurs que `Account.account_situation` | Copie de la situation du compte | Calculé par GOR | non |
| `recommendation_status` | Statut de la recommandation pour ce compte | texte | `NEW` | non précisé | — (pas de liste dans `referentiels.mjs` ; `NEW` partout) | — | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

#### OpportunityEvidence (`opportunity_evidence.json`, 12 lignes)

Le lien entre une piste et une preuve.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `opportunity_id` | Piste | texte | `OPP-001` | non précisé | — | Doit exister dans `opportunities.json`. Chaque piste a au moins une preuve (§9.1) | Calculé par GOR | non |
| `evidence_id` | Preuve | texte | `DOC-PRJ-001` | non précisé | — | Doit exister dans `evidence.json` | Calculé par GOR | non |
| `evidence_role` | Rôle de la preuve dans la piste | texte | `SOURCE_OUTCOME` | non précisé | — (pas de liste dans `referentiels.mjs` ; `SOURCE_OUTCOME`, `TARGET_BLOCKER`, `SIGNAL`, `REFERENCE_OUTCOME` dans le jeu) | — | Calculé par GOR | non |
| `relevance_reason` | Pourquoi cette preuve compte | texte | Validation client du projet de référence | non précisé | — | — | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Preparation (`preparations.json`, 6 lignes)

Le brief de préparation d'une piste (spec GOR V3 §5.4), un par piste. Produit par `buildBriefs` (`web/scripts/gor/briefs.mjs`) : des règles, sans modèle d'IA.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | Valeurs fermées | Règle de qualité | Demain | Personnel |
|---|---|---|---|---|---|---|---|---|
| `preparation_id` | Identifiant du brief | texte | `PREP-001` | non précisé | — | Unique | Calculé par GOR | non |
| `opportunity_id` | Piste du brief | texte | `OPP-001` | non précisé | — | Doit exister dans `opportunities.json` | Calculé par GOR | non |
| `account_id` | Compte du brief | texte | `ACC-002` | non précisé | — | Doit exister dans `accounts.json` | Calculé par GOR | non |
| `user_id` | Commercial à qui le brief est destiné | texte | `USER-002` | non précisé | — | Égal à l'`account_owner_id` du compte (§7.4). L'API refuse le brief à tout autre commercial (403) | Calculé par GOR | oui (identifie un salarié) |
| `version` | Version du brief | nombre | `1` | non précisé | — | — | Calculé par GOR | non |
| `generated_at` | Date de génération | date | 2026-12-02 | non précisé | — | Date de calcul | Calculé par GOR | non |
| `model_version` | Version des règles qui ont écrit le brief | texte | `gor-data-1.0` | non précisé | — | Une version de règles, pas un modèle d'IA | Calculé par GOR | non |
| `status` | Statut du brief | texte | `DRAFT` | non précisé | — (pas de liste dans `referentiels.mjs` ; `DRAFT` partout) | — | Calculé par GOR | non |
| `structured_content` | Contenu du brief, en 8 blocs (ci-dessous) | objet | — | non précisé | — | Ne cite aucun contact inactif ou non autorisé (§7.4, contrôlé) | Calculé par GOR | oui (cite des contacts) |
| `structured_content.client_context` | Contexte du client | texte | VitaSpring Drinks (Belgique) : fabricant de boissons fonctionnelles… | non précisé | — | — | Calculé par GOR | non |
| `structured_content.trigger_and_date` | Déclencheur et date | texte | Projet bloqué, dernière activité le 15 novembre 2026 (suivi projet). | non précisé | — | — | Calculé par GOR | non |
| `structured_content.givaudan_relevance` | Pourquoi Givaudan est légitime | texte | FreshWave Beverages voulait réduire la teneur en sucre… | non précisé | — | — | Calculé par GOR | non |
| `structured_content.recommended_next_action` | Prochaine action recommandée | texte | Proposer à VitaSpring Drinks une revue technique avec nos experts… | non précisé | — | — | Calculé par GOR | non |
| `structured_content.supporting_resources` | Personnes et documents utiles | liste de textes | `["Emma Laurent, Product Development Manager (chef de projet)", …]` | non précisé | — | Seulement des contacts actifs et autorisés du compte | Calculé par GOR | oui (nom et fonction de contacts) |
| `structured_content.watchouts` | Points de vigilance | liste de textes | `["Rien ne garantit que la même méthode marchera…", "Données simulées pour la démonstration."]` | non précisé | — | Reprend les `limitations` de la piste | Calculé par GOR | non |
| `structured_content.discovery_questions` | Questions à poser au client | liste d'objets (`question`, `why`, `info_sought`, `source_references`) | `{"question": "Jusqu'où voulez-vous réduire le sucre…", …}` | non précisé | — | De 0 à 3 questions (spec GOR V3 §5.3). Une question vise une inconnue réelle et dit ce qu'il faut rapporter (`LISEZMOI.md`) | Calculé par GOR | non |
| `structured_content.source_references` | Preuves du brief | liste de textes | `["DOC-PRJ-001", "EV-BLK-PRJ-002"]` | non précisé | — | Les `evidence_ids` de la piste pour ce compte | Calculé par GOR | non |
| `is_simulated` | Donnée simulée | booléen | `true` | non précisé | — | Toujours `true` | — | non |

### Différences (pour information)

**Avec les fichiers de l'app (`app-hackathon/web/data/json`).** `export_app.json` relie 10 lignes ajoutées dans l'app à leur identifiant GOR : 2 clients (`21` = `ACC-001`, `22` = `ACC-002`), 2 projets (`proj-21a` = `PRJ-001`, `proj-22a` = `PRJ-002`), 2 pistes (`opp-22a` = `OPP-001`, `opp-22b` = `OPP-002`, avec leurs `evidence_ids`) et 4 signaux (`sig-22a1` et `sig-22b1` = `DOC-PRJ-001`, `sig-22a2` = `PRJ-002`, `sig-22b2` = `EV-BLK-PRJ-002`).

**Correspondance des noms.**

| GOR V3 | App (`web/data/json`) | Prototype v2 (`data/demo_v2`) |
|---|---|---|
| `Account.account_id` (`ACC-001`) | `clients.id` (`21`) | `clients.id` (`C-01`) |
| `account_name` | `name` | `name` |
| `industry` (6 valeurs en anglais) | `sector` | `sector` |
| `country`, `relationship_status` | `country`, `relationship_status` | `country`, `relationship_status` |
| `account_owner_name` | `account_manager` | `account_manager` (un rôle, jamais un nom) |
| `commercial_region` | `region` | — |
| `account_situation` | — | `commercial_situation` (texte libre) |
| `project_history` | — | `history_summary` |
| `last_updated_at` | `last_updated` | `last_updated` |
| `Project.project_id`, `account_id`, `project_name`, `project_status`, `project_start_date` | `projects.id`, `client_id`, `name`, `status`, `start_date` | mêmes noms que l'app |
| `customer_need`, `initial_problem`, `solution_category`… | `description` (texte libre) | `description` |
| `Opportunity.opportunity_id`, `title`, `summary`, `scenario_type`, `lifecycle_status`, `suggested_action` | `opportunities.id`, `title`, `description`, `category`, `status`, `next_action` | mêmes noms que l'app |
| `relevance`, `evidence_strength` (niveau et raisons) | `priority`, `estimated_potential`, `feasibility`, `complexity` | mêmes champs que l'app, plus `priority_max`, `priority_status`, `missing_criteria` |
| `OpportunityAccount.match_reason` | `opportunity-justifications.reasoning` (= `match_reason` + « Données simulées pour la démonstration. ») | `opportunities.justification` (phrases avec `evidence_type` et `sources`) |
| `Evidence` (une preuve) | `signals` : une ligne par preuve (`source_type`, `source_date`, `confidence`, `evidence_type`) | `signals` (`source_ref`, `is_real_source`) |
| `Signal` (fait public : `source_url`, `published_at`, `freshness_status`) | — | — |
| `Preparation.structured_content.discovery_questions` (`question`, `why`, `info_sought`) | `suggested-questions` (même format de question, d'après `LISEZMOI.md`) | `meeting_context.json` (`questions`) |
| `Contact` | — | — (interdit : règle 8 de `MODELE_DONNEES.md`) |

Dans l'export vers l'app, la complexité des deux pistes P0 vaut « moyenne » par défaut : l'app l'exige et les données GOR ne la donnent pas (`LISEZMOI.md`, question 11).

## Prototype v2 (avant DATA V3)

Mission O4 · Ossama · Établi le 19/11/2026 à partir de `data/demo_v2/MODELE_DONNEES.md` et des fichiers de `data/demo_v2/`.

But : que Tech, le Product et la Data donnent le même sens au même mot. Les exemples viennent du jeu de démo ou de `MODELE_DONNEES.md` (données fictives).

### Lire ce document

- **Type :** texte, nombre, date (AAAA-MM-JJ), oui/non, liste, objet. « Texte (liste fermée) » veut dire que seules certaines valeurs sont permises ; elles sont données dans la colonne « Ce qu'il veut dire ».
- **Obligatoire :** « oui » = le champ est toujours présent. « Oui, peut être vide » = toujours présent, mais il peut valoir `null` ou une liste vide.
- **D'où il viendrait demain :** **hypothèse de travail, à confirmer avec l'équipe.** Le document de missions ne définit pas les trois outils de Givaudan. D'après ses tableaux de KPI, **Salesforce** est le CRM (clients, opportunités, rendez-vous) et **Pegasus** gère les briefs et les projets. Aucune ligne n'est attribuée à **Atlas** : son contenu est à confirmer. Deux autres origines sont possibles : « calculé par l'outil » (rien à importer) et « source publique » (Open Food Facts, INSEE, Union européenne).
- **Donnée personnelle :** « oui » si le champ contient, ou peut contenir, le nom d'une personne (voir `RGPD.md`).

### Les mots qui comptent

| Mot | Code dans les données | Ce qu'il veut dire |
|---|---|---|
| Projet | `Project` | Un travail **déjà engagé** avec le client |
| Opportunité | `Opportunity` | Un besoin possible, **pas encore engagé**. Jamais saisie à la main : elle est détectée à partir des signaux |
| Opportunité détectée | `status = detected` | L'outil a repéré une piste dans les signaux, mais le client n'a pas exprimé ce besoin lui-même |
| **Opportunité à qualifier** | `status = to_qualify` | Le client a exprimé ce besoin lui-même. Il reste à le qualifier au rendez-vous : objectifs, besoin réel, contraintes, budget, calendrier, critères de décision |
| Opportunité confirmée | `status = confirmed` | Objectifs et besoin réel confirmés dans les notes du rendez-vous, puis validés par le commercial |
| Signal | `Signal` | Une information datée qui justifie une opportunité. Signal client (propre à un client) ou signal de marché (public, propre à aucun client) |
| Fait / hypothèse / à confirmer | `fact` / `hypothesis` / `to_confirm` | Nature d'une information. Une hypothèse seule ne suffit jamais à créer une opportunité |
| Confirmé / à vérifier | `confirmed` / `to_verify` | Statut d'un élément du compte rendu : dit clairement dans les notes, ou déduit et incertain |
| Points de la checklist | `client_objectives`, `real_need`, `technical_constraints`, `budget_constraints`, `timeline`, `decision_criteria` | Les 6 informations à obtenir pendant le rendez-vous : objectifs du client, besoin réel, contraintes techniques, contraintes budgétaires, calendrier, critères de décision |

### 1. Clients

Fichier `clients.json`. Un client du portefeuille.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | D'où il viendrait demain | Donnée personnelle |
|---|---|---|---|---|---|---|
| `id` | Identifiant du client : `C-` + 2 chiffres | Texte | `C-01` | Oui | Salesforce (identifiant du compte) | Non |
| `name` | Nom de l'entreprise cliente | Texte | `Maison Nova Drinks` | Oui | Salesforce | Non |
| `sector` | Secteur d'activité | Texte | `Boissons` | Oui | Salesforce | Non |
| `country` | Pays, en français | Texte | `France` | Oui | Salesforce | Non |
| `account_manager` | Responsable commercial du compte. Dans la démo : un rôle, jamais un nom | Texte | `KAM senior Boissons (fictif)` | Oui | Salesforce (propriétaire du compte) | **Oui** si c'est un nom de personne |
| `relationship_status` | Statut de la relation : `strategic` (stratégique), `active` (actif), `to_develop` (à développer) | Texte (liste fermée) | `strategic` | Oui | Salesforce | Non |
| `last_updated` | Date de la dernière mise à jour des informations du client | Date | `2026-11-05` | Oui | Salesforce | Non |
| `commercial_situation` | Situation commerciale, en 2 phrases au plus | Texte | `Client établi en croissance, avec plusieurs projets actifs. …` | Oui | Salesforce (saisi par le commercial) | Non |
| `history_summary` | Résumé de l'historique, en 2 ou 3 phrases | Texte | `Partenaire de longue date sur les arômes de ses boissons. …` | Oui | Salesforce (saisi par le commercial) | Non |

Les compteurs (projets actifs, opportunités détectées, à qualifier) ne sont pas stockés : l'API v2 les calcule (`active_projects`, `detected_opportunities`, `to_qualify`).

### 2. Projets

Fichier `projects.json`. Un travail déjà engagé avec le client.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | D'où il viendrait demain | Donnée personnelle |
|---|---|---|---|---|---|---|
| `id` | Identifiant du projet : `P-` + 2 chiffres | Texte | `P-01` | Oui | Pegasus | Non |
| `client_id` | Client du projet (`id` d'un client) | Texte | `C-01` | Oui | Pegasus, relié au compte Salesforce | Non |
| `name` | Nom du projet, sans vrai nom de produit ni de marque | Texte | `Reformulation de l'arôme agrumes de la gamme existante` | Oui | Pegasus | Non |
| `description` | Description courte | Texte | `Travail en cours sur la gamme de boissons aromatisées existante : …` | Oui | Pegasus | Non |
| `status` | Statut : `active` (en cours) ou `completed` (terminé) | Texte (liste fermée) | `active` | Oui | Pegasus | Non |
| `start_date` | Date de début | Date | `2026-10-10` | Oui | Pegasus | Non |

### 3. Opportunités

Fichier `opportunities.json`. Un besoin possible, pas encore engagé.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | D'où il viendrait demain | Donnée personnelle |
|---|---|---|---|---|---|---|
| `id` | Identifiant : `O-` + 2 chiffres | Texte | `O-01` | Oui | Calculé par l'outil (détection) | Non |
| `client_id` | Client concerné | Texte | `C-01` | Oui | Calculé par l'outil, à partir des signaux du client | Non |
| `title` | Intitulé de l'opportunité | Texte | `Nouvelle gamme de boissons fonctionnelles` | Oui | Calculé par l'outil (règle de détection) | Non |
| `description` | Explication brève | Texte | `Le client s'intéresse à une nouvelle catégorie, les boissons fonctionnelles : …` | Oui | Saisi par le commercial (Salesforce) | Non |
| `category` | Catégorie : `Nouvelle gamme`, `Extension de gamme`, `Nouvelle formulation`, `Amélioration produit`, `Optimisation`, `Nouvelle référence` | Texte | `Nouvelle gamme` | Oui | Calculé par l'outil (règle de détection) | Non |
| `status` | `detected` (détectée), `to_qualify` (à qualifier), `confirmed` (confirmée) : voir « Les mots qui comptent » | Texte (liste fermée) | `to_qualify` | Oui | Calculé par l'outil, puis mis à jour dans Salesforce une fois confirmée | Non |
| `priority` | Priorité : `high`, `medium`, `low`. Calculée par la grille de qualification ; si des critères sont inconnus, on prend leurs valeurs les plus basses | Texte (liste fermée) | `medium` | Oui | Calculé par l'outil | Non |
| `priority_max` | Priorité obtenue avec les valeurs les plus hautes des critères inconnus | Texte (liste fermée) | `high` | Oui | Calculé par l'outil | Non |
| `priority_status` | `stable` (la priorité ne changera pas) ou `provisional` (elle peut changer quand les critères inconnus seront connus) | Texte (liste fermée) | `provisional` | Oui | Calculé par l'outil | Non |
| `missing_criteria` | Critères encore inconnus, à vérifier au prochain rendez-vous : `estimated_potential`, `feasibility`, `complexity` | Liste | `["feasibility"]` | Oui, peut être vide | Calculé par l'outil | Non |
| `estimated_potential` | Potentiel indicatif : `low`, `medium`, `high`, ou `null` si inconnu. **Jamais un montant** | Texte (liste fermée) | `high` | Oui, peut être vide | Saisi par le commercial (Salesforce) | Non |
| `feasibility` | Faisabilité : `low`, `medium`, `high`, ou `to_confirm` si inconnue | Texte (liste fermée) | `to_confirm` | Oui | Saisi par le commercial (Salesforce) | Non |
| `complexity` | Complexité technique : `low`, `medium`, `high`, ou `to_confirm` si inconnue. Une complexité élevée fait baisser la priorité | Texte (liste fermée) | `high` | Oui | Saisi par le commercial (Salesforce) | Non |
| `next_action` | Prochaine action recommandée | Texte | `Organiser un échange avec le client afin de confirmer son intérêt …` | Oui | Saisi par le commercial (Salesforce) | Non |
| `justification` | Pourquoi l'opportunité est proposée (détail ci-dessous). Générée par règles, sans LLM | Objet | voir ci-dessous | Oui | Calculé par l'outil | Non |

**Détail de `justification`.** Chaque rubrique est une liste de phrases. Chaque phrase porte `text` (la phrase), `evidence_type` (`fact`, `hypothesis`, `to_confirm`) et `sources` (d'où elle vient, jamais vide).

| Rubrique | Ce qu'elle veut dire | Exemple de phrase |
|---|---|---|
| `client_need` | Besoin du client : ce qu'il a dit ou fait | `Compte rendu de l'échange commercial du 05/11/2026 : …` (source `S-01`) |
| `why_now` | Pourquoi maintenant : signal le plus récent, puis tendances de marché | `Signal le plus récent : compte rendu du 05/11/2026 (S-01).` |
| `value_for_givaudan` | Intérêt pour Givaudan : potentiel (un niveau, jamais un montant), statut de la relation, cadre réglementaire | `Valeur commerciale estimée : potentiel élevé (niveau, jamais un montant), …` |
| `internal_teams` | Équipes à mobiliser : `application`, `creation`, `marketing`, `regulatory` (liste de codes, pas de phrases) | `["application", "creation", "marketing"]` |
| `facts` | Faits | – |
| `hypotheses` | Hypothèses | – |
| `to_confirm` | Points à confirmer (statut non confirmé, critères inconnus, priorité provisoire) | – |
| `risks` | Risques (complexité, faisabilité, contraintes connues) | – |

### 4. Signaux

Fichier `signals.json`. Une information datée qui justifie une opportunité.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | D'où il viendrait demain | Donnée personnelle |
|---|---|---|---|---|---|---|
| `id` | Identifiant : `S-` + 2 chiffres | Texte | `S-01` | Oui | Calculé par l'outil (à l'import) | Non |
| `opportunity_id` | Opportunité que le signal justifie. Rempli par la détection, jamais à la main | Texte | `O-01` | Oui | Calculé par l'outil | Non |
| `client_id` | Client dont parle le signal ; `null` pour un signal de marché | Texte | `C-01` | Oui, peut être vide | Salesforce ou Pegasus, selon le type de source | Non |
| `category` | Catégorie à laquelle se rattache un signal de marché ; `null` pour un signal client | Texte | `Nouvelle gamme` | Oui, peut être vide | Calculé par l'outil | Non |
| `description` | Ce que dit le signal | Texte | `Compte rendu de l'échange commercial du 05/11/2026 : le client exprime un intérêt …` | Oui | Salesforce (compte rendu, demande), Pegasus (historique de projet), ou source publique (marché) | **Oui, possible** : un compte rendu peut citer une personne |
| `source_type` | Type de source : `meeting_report` (compte rendu), `client_request` (demande du client), `project_history` (historique de projet), `market_trend` (tendance de marché), `commodity_price` (prix d'une matière première), `company_report` (rapport d'entreprise), `regulation` (règlement) | Texte (liste fermée) | `meeting_report` | Oui | Déduit de l'origine du signal | Non |
| `source_date` | Date de l'information ; pour une tendance, la fin de la période observée | Date | `2026-11-05` | Oui | Comme `description` | Non |
| `confidence` | Fiabilité : `low`, `medium`, `high` | Texte (liste fermée) | `high` | Oui | Calculé par l'outil, ou saisi par le commercial | Non |
| `evidence_type` | Nature : `fact` (fait), `hypothesis` (hypothèse), `to_confirm` (à confirmer) | Texte (liste fermée) | `fact` | Oui | Saisi par le commercial, ou calculé par l'outil | Non |
| `is_real_source` | La source existe-t-elle vraiment ? (`false` = inventée pour la démo) | Oui/non | `false` | Oui | Calculé par l'outil | Non |
| `source_ref` | Où retrouver la source : adresse web ou fichier. Peut être vide seulement si la source est inventée | Texte | `data/signaux/signaux_marche.json#OPP-01 (…)` | Oui, peut être vide | Lien vers la fiche Salesforce ou Pegasus, ou adresse de la source publique | Non |

### 5. Rendez-vous

Fichier `meetings.json`. Un rendez-vous commercial préparé avec le Meeting Copilot.

| Champ | Ce qu'il veut dire | Type | Exemple | Obligatoire | D'où il viendrait demain | Donnée personnelle |
|---|---|---|---|---|---|---|
| `id` | Identifiant : `M-` + 2 chiffres | Texte | `M-01` | Oui | Salesforce (événement) | Non |
| `client_id` | Client rencontré, le même que celui de l'opportunité | Texte | `C-01` | Oui | Salesforce | Non |
| `opportunity_id` | Opportunité dont on parle | Texte | `O-01` | Oui | Calculé par l'outil | Non |
| `date` | Date du rendez-vous | Date | `2026-11-10` | Oui | Salesforce (agenda) | Non |
| `status` | `planned` (prévu) ou `completed` (réalisé) | Texte (liste fermée) | `completed` | Oui | Salesforce | Non |
| `objective` | Objectif du rendez-vous | Texte | `Comprendre les intentions du client concernant le développement d'une nouvelle gamme …` | Oui | Calculé par l'outil, modifiable par le commercial | Non |
| `questions` | Les 3 questions suggérées (détail ci-dessous) | Liste d'objets | `[{"question": "Quels nouveaux segments de boissons envisagez-vous …", …}]` | Oui | Calculé par l'outil | Non |
| `answers` | Réponses obtenues, chacune reliée à un point de la checklist ; vide si le rendez-vous est prévu | Liste d'objets | `[{"information_sought": "timeline", "answer": "Premier test au printemps."}]` | Oui, peut être vide | Saisi par le commercial dans l'outil | **Oui, possible** |
| `collected_points` | Points de la checklist cochés pendant le rendez-vous ; vide s'il est prévu | Liste | `["client_objectives", "real_need", "technical_constraints", "timeline", "decision_criteria"]` | Oui, peut être vide | Saisi par le commercial dans l'outil | Non |
| `notes` | Notes libres du rendez-vous ; vides s'il est prévu | Texte | `Le client veut lancer deux boissons fonctionnelles sous sa propre marque. …` | Oui, peut être vide | Saisi par le commercial dans l'outil, puis copié dans Salesforce | **Oui, possible** : c'est le champ le plus à risque |
| `summary` | Le compte rendu (détail ci-dessous) ; `null` tant qu'il n'est pas généré | Objet | voir ci-dessous | Oui, peut être vide | Calculé par l'outil, validé par le commercial | **Oui, possible** (il recopie des passages des notes) |
| `next_actions` | Prochaines actions, recopiées du compte rendu ; vide si le rendez-vous est prévu | Liste | `["Vérifier auprès du client : Lancement envisagé pour septembre 2027, …"]` | Oui, peut être vide | Calculé par l'outil, puis tâches dans Salesforce | Non |

**Détail de `questions` et `answers`.**

| Champ | Ce qu'il veut dire | Exemple |
|---|---|---|
| `questions[].question` | La question à poser | `Quels nouveaux segments de boissons envisagez-vous de développer dans les prochains mois ?` |
| `questions[].why` | Pourquoi elle est importante | `Comprendre les ambitions du client et repérer de nouveaux besoins.` |
| `questions[].information_sought` | Le point de la checklist qu'elle cherche à obtenir | `client_objectives` |
| `answers[].information_sought` | Le point de la checklist auquel la réponse se rapporte | `timeline` |
| `answers[].answer` | La réponse obtenue | `Premier test au printemps.` |

**Détail de `summary` (le compte rendu).** Les rubriques `needs`, `technical_constraints`, `budget_constraints`, `timeline`, `missing_information`, `next_actions` et `internal_teams` sont des listes d'éléments. Chaque élément porte `point` (point de la checklist), `text`, `status` (`confirmed` ou `to_verify`) et `excerpt` (le passage des notes, mot pour mot, dont il vient).

| Champ | Ce qu'il veut dire | Exemple |
|---|---|---|
| `summary` | Résumé du rendez-vous | `Rendez-vous avec Maison Nova Drinks au sujet de « Nouvelle gamme de boissons fonctionnelles ». …` |
| `needs` | Besoins : objectifs, besoin réel, critères de décision | `Objectifs du client : Le client veut lancer deux boissons fonctionnelles sous sa propre marque.` (`confirmed`) |
| `technical_constraints` | Contraintes techniques | – |
| `budget_constraints` | Contraintes budgétaires | – |
| `timeline` | Calendrier ; tout passe en `to_verify` si les notes citent deux dates différentes | – |
| `missing_information` | Points de la checklist encore manquants | – |
| `next_actions` | Prochaines actions, toujours `to_verify` | – |
| `internal_teams` | Équipes à mobiliser, avec la raison ; chaque élément porte aussi `team` | `Application : une contrainte technique est notée.` |
| `opportunity_decision` | Statut proposé pour l'opportunité : `confirmed`, `to_qualify` ou `discarded` (écartée, prévu pour plus tard) | `confirmed` |
| `decision_reason` | Raison de ce statut | `Objectifs du client et besoin réel confirmés dans les notes : …` |
| `generated_by` | Moteur réellement utilisé : `rules_v1` (règles) ou `llm_v2` (IA locale) | `rules_v1` |
| `engine` | Moteur demandé, moteur utilisé, modèle, raison d'un retour aux règles, résultat du garde-fou | `{"requested": "rules_v1", "used": "rules_v1", "model": null, …}` |
| `validated` | Le commercial a-t-il validé le compte rendu ? | `false` |

### 6. Différences avec l'application de Tech (pour information)

> **Mise à jour du 28/11/2026.** Un correctif pour l'application (rôles à la place des noms, module de correspondance des valeurs) est prêt dans `propositions/app-tech/`, à discuter en groupe. Les noms de personnes sont déjà retirés de la copie de ces données dans `ia/donnees/clients.json`.

Comparaison faite avec les fichiers de `app-hackathon/web/data/json/` présents sur le poste d'Ossama (version du 12/11/2026). Les deux côtés n'ont pas le même jeu de données : Tech a 12 clients, 27 projets, 18 opportunités, 18 signaux et 11 rendez-vous ; la démo v2 de la Data a 3 clients, 7 projets, 6 opportunités, 11 signaux et 2 rendez-vous.

#### Champs qui n'ont pas le même nom

| Objet | Côté Data (`demo_v2`, API v2) | Côté Tech (`web/data/json/`) | Remarque |
|---|---|---|---|
| Clients | `active_projects` | `projectsCount` | La Data le calcule, Tech le stocke |
| Clients | `detected_opportunities` | `opportunitiesDetected` | Idem |
| Clients | `to_qualify` | `opportunitiesToQualify` | Idem |
| Questions suggérées | `information_sought` | `info_sought` (`suggested-questions.json`) | Même sens |
| Justification | `to_confirm` (stocké) ; `to_verify` (renvoyé par l'API v2) | `to_verify` (`opportunity-justifications.json`) | L'API v2 garde `to_verify` pour Tech |

#### Champs présents d'un seul côté

| Objet | Seulement côté Data | Seulement côté Tech |
|---|---|---|
| Clients | `commercial_situation`, `history_summary` | – (la synthèse est dans un fichier à part, `clients-insights.json`) |
| Opportunités | `priority_max`, `priority_status`, `missing_criteria`, `justification` | – (la justification est dans un fichier à part, `opportunity-justifications.json`, avec `reasoning` et `to_verify`) |
| Signaux | `client_id`, `category`, `is_real_source`, `source_ref` | – |
| Rendez-vous | `collected_points` | – |
| Questions suggérées (fichier) | `known`, `missing` (`meeting_context.json`) | `id`, `client_id`, `blocker` (`suggested-questions.json`) |
| Questions suggérées (chaque question) | `id`, `opportunity_id`, `opportunity_link`, `origin` | – |

#### Même nom, contenu différent

| Champ | Côté Data | Côté Tech |
|---|---|---|
| Identifiants | `C-01`, `P-01`, `O-01`, `S-01`, `M-01` | `1`, `proj-1a`, `opp-1a`, `sig-1a`, `meet-1a` |
| `clients.last_updated` | `2026-11-05` | `05/11/2026` (format français) |
| `clients.relationship_status` | Codes : `strategic`, `active`, `to_develop` | Libellés : `Client stratégique`, `Actif`, `En négociation` (« En négociation » n'a pas d'équivalent côté Data) |
| `clients.account_manager` | Un rôle (`KAM senior Boissons (fictif)`) | **Des noms de personnes** (10 noms différents, par exemple `Thomas Leroy`) : contraire à la règle 8 de `MODELE_DONNEES.md` et à `RGPD.md` |
| `projects.status` | `active`, `completed` | `actif` |
| `opportunities.status` | `detected`, `to_qualify`, `confirmed` | `detectee`, `a_qualifier` |
| `opportunities.priority` | `high`, `medium`, `low` | `haute`, `moyenne`, `basse` |
| `opportunities.estimated_potential` | `high`, `medium`, `low`, `null` | `elevee`, `moyenne`, `faible`, `null` |
| `opportunities.feasibility` | `high`, `medium`, `low`, `to_confirm` | `elevee`, `moyenne`, `a_confirmer` |
| `opportunities.complexity` | `high`, `medium`, `low`, `to_confirm` | `elevee`, `moyenne`, `faible` |
| `opportunities.category` | 6 catégories | 14 catégories, dont `Réduction de sel` et `Nouvelle fragrance` |
| `signals.source_type` | `meeting_report`, `client_request`, `project_history`, `market_trend`, `commodity_price`, `company_report`, `regulation` | `compte_rendu`, `demande_client`, `historique`, `projet`, `veille_marche` (`historique` et `projet` correspondent tous deux à `project_history` ?) |
| `signals.confidence` | `high`, `medium`, `low` | `haute`, `moyenne`, `faible` |
| `signals.evidence_type` | `fact`, `hypothesis`, `to_confirm` | `fait`, `hypothese` (pas de « à confirmer ») |
| `meetings.status` | `planned`, `completed` | `a_preparer`, `realise` |
| `meetings.questions` | Liste d'objets `{question, why, information_sought}` | Liste de textes |
| `meetings.answers` | Liste d'objets `{information_sought, answer}` | Liste de textes |
| `meetings.summary` | Objet compte rendu (rubriques, statuts, extraits) | Un texte |

Pour brancher l'application sur les données de la Data, il faudra une table de correspondance des valeurs : codes anglais côté Data, libellés français affichés par l'application.
