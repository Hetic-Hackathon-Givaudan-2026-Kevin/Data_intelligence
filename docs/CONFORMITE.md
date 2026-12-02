# Conformité – Opportunity Radar (G03)

Ossama · 30/11/2026 · Architecture du 30/11 : front Next.js sur Vercel, back FastAPI, PostgreSQL, réponses du LLM pré-générées.

Ce document répond à la question : **avons-nous le droit d'utiliser ces données, et l'outil respecte-t-il les règles ?** Pour chaque donnée, il dit d'où elle vient, comment elle a été faite et pourquoi. Il complète `RGPD.md` (écrit pour l'ancienne version, avec l'IA sur le PC) et `TRACABILITE.md`.

> Je ne suis pas juriste. Ce document rassemble les faits vérifiés et les règles avec leurs sources. Les décisions finales reviennent au service juridique et au délégué à la protection des données (DPO) de Givaudan.

## En bref

| Question | Réponse | Détail |
|---|---|---|
| Y a-t-il des données personnelles réelles ? | Non. Tout est fictif. Le jeu de référence de la V3 contient des noms de personnes inventés (commerciaux, contacts) : aucune personne réelle | Sections 1 et 9 |
| Les vraies sources sont-elles utilisables ? | Oui : 3 sources ouvertes, plus le rapport public de Givaudan, cité sans être recopié. Chaque licence est respectée | Section 2 |
| Point à décider en groupe | Des fiches fictives portent les noms de vraies marques (PepsiCo, Danone, Nestlé…) | Section 3 |
| Les modèles et logiciels sont-ils utilisables ? | Oui : licences libres qui permettent l'usage commercial | Section 4 |
| Que change la nouvelle architecture ? | Plus aucun LLM en ligne. Avec de vraies données, il faudrait des hébergements en Europe et des contrats avec chaque hébergeur | Section 5 |
| Le règlement européen sur l'IA s'applique-t-il ? | Pas au prototype (pas mis sur le marché). Pour l'outil réel : obligations de transparence, déjà prévues dans le prototype | Section 6 |
| Que change la spécification V3 ? | Une entité Contact, une preuve pour chaque phrase factuelle, les droits respectés jusqu'à l'affichage, pas de réseaux sociaux sans validation juridique | Section 9 |

## 1. Chaque jeu de données : d'où il vient, comment, pourquoi

| Jeu | Contenu | Réel ou fictif | Comment il a été fait | Pourquoi on en a besoin | Données personnelles |
|---|---|---|---|---|---|
| **Données GOR (DATA V3) d'Amir** (`app-hackathon/web/data/gor`, depuis le 02/12) | 30 comptes, 10 contacts, 46 projets, 3 signaux, 9 preuves, 5 relations entre projets, 6 pistes, 6 briefs, 18 cas de test P0 | Fictif : toutes les lignes portent `is_simulated: true`. Vient du document Product DATA V3 du 02/12 (10 comptes §1.3, contacts §7.3, projets) et des 20 fiches existantes de l'app, renumérotées ACC-011 à ACC-030 | Généré par les scripts `web/scripts/gor` (`pnpm run gor:build`, contrôle `pnpm run check:gor`) ; contrôlé de façon indépendante par `data/gor/controle_data_v3.py` (`CONTROLE_DATA_V3.md`) | Démo P0 : les deux scénarios VitaSpring (réutiliser un projet réussi, débloquer un projet) avec pistes, preuves et briefs | Noms inventés de contacts et de commerciaux ; `business_email` et `business_phone` vides partout (`RGPD.md`, section 1, « Données GOR ») |
| `data/demo_v2/` | 3 clients, 7 projets, 6 opportunités, 11 signaux, 2 rendez-vous | Fictif. Noms d'entreprises inventés ; 5 signaux sur 11 citent une vraie source (section 2) | Écrit par l'équipe, assemblé par `generer_demo_v2.py` | Démo v2 : détection, justification, préparation et compte rendu | Aucune : `account_manager` est un rôle (règle 8 de `MODELE_DONNEES.md`) |
| `data/demo/` | 8 clients, 12 opportunités, 36 questions, 5 bonnes pratiques | Fictif, noms inventés. Les tendances de marché marquées `real` viennent d'Open Food Facts | Écrit par l'équipe | Premier jeu de démo de l'application | Aucune : profils « Commercial Junior (démo) » et « Commercial Senior (démo) » |
| `data/signaux/signaux_marche.json` | Évolution de la part de produits par tendance, 2019 à 2025 | **Réel** : calculé sur Open Food Facts | `extraire_off.py` puis `calculer_signaux.py` (méthode dans `data/signaux/README.md`) | Remplacer des tendances inventées par des chiffres vérifiables | Aucune : chiffres agrégés |
| `data/questions/` | Banque de 36 questions pour 12 opportunités | Écrit par l'équipe ; la colonne `Origine` dit d'où vient chaque question (sujet, proposition d'Amir, nouvelle) | `convertir.py` transforme le CSV en JSON | Questions à poser au rendez-vous | Aucune |
| `data/cas_test/` | 30 comptes rendus de test | Fictif, généré (graine 42) | `generer_cas_test.py` | Mesurer l'extraction du compte rendu | Aucune : « Client test T-01 »… |
| `fiches_clients/` et fiches de l'API RAG | 6 fiches clients, 18 questions préparées | Fictif. **3 noms de vraies marques** (PepsiCo, Danone, Nestlé) et 3 noms inventés | Dérivées du jeu de Tech par `build_fiches.py` | Base de la recherche (RAG) et des questions | Rôles à la place des noms depuis le 28/11 dans ce dépôt ; correctif proposé pour l'API RAG (`RGPD.md`, écart 1) |
| `ia/donnees/` | Jeu de l'API V1 : 12 clients | Fictif. **9 noms de vraies marques** (PepsiCo, Danone, Nestlé, L'Oréal, Unilever, Coca-Cola, Mondelez, L'Occitane, Yves Rocher) | Repris du jeu de Tech | API V1 | Rôles à la place des noms depuis le 28/11 |
| `data/precalcul/reponses_precalculees.json` (à générer) | Questions rédigées par le LLM, relues par l'équipe | Texte généré à partir des fiches fictives | `precalculer.py`, puis relecture (`TRACABILITE.md`, section 4) | Démo en ligne sans LLM | Aucune : `verifie_par` est un rôle (règle R7) |
| Table `journal_appels` (à créer) | Date, route, identifiant client, modèle, source, durée, code | Produit par l'outil | `data/precalcul/schema.sql` | Retrouver l'origine d'un résultat | Aucune tant qu'on n'ajoute pas d'identifiant de commercial (`TRACABILITE.md`, section 3) |

## 2. Les vraies sources et le droit de les utiliser

| Source | Utilisée pour | Licence ou droits | Ce que la licence demande | Fait dans le dépôt |
|---|---|---|---|---|
| Open Food Facts | Signaux S-02 et S-05, `signaux_marche.json` | ODbL 1.0 (base de données) | Citer Open Food Facts ; une base dérivée reste sous ODbL | Oui : `data/signaux/README.md` et champ `licence` du JSON. `signaux_marche.json` est déclaré base dérivée sous ODbL |
| INSEE, indice du prix du sucre (série 010002028) | Signal S-08 | Licence Ouverte 2.0 (Etalab) | Mention « Source : Insee » | Oui dans `data/sources/README_sources.md`. À afficher aussi à l'écran, à côté du signal |
| Commission européenne, liste des arômes autorisés | Signal S-11 | CC BY 4.0 | Citer « © Union européenne » | Oui dans `data/sources/README_sources.md` |
| Rapport intégré Givaudan 2025 | Signal S-09 | Document public, protégé par le droit d'auteur de Givaudan | Citer la référence ; ne pas recopier de longs passages | Oui : titre, pages 49-50 et lien. Aucun passage recopié |

**Sources écartées, et pourquoi.** La méthode compte autant que le résultat : MeetingBank et DialogSum ont été refusées parce que leur licence (CC BY-NC-SA 4.0) interdit l'usage commercial, et MeetingBank nomme des élus. Oqali a été refusé faute de licence trouvée. Règles appliquées : licence claire, aucune donnée personnelle, aucune API payante, aucun scraping. Détail : `data/sources/README_sources.md`.

## 3. Noms de vraies marques dans des données fictives

**Le fait.** Le `README.md` du dépôt le dit : les fiches reprennent des noms de marques réelles « à titre d'illustration uniquement ». Ces fiches leur prêtent des situations inventées (budgets, projets, points à confirmer). Le jeu `data/demo_v2/` a fait l'autre choix : des noms inventés, avec la mention « toute ressemblance avec une entreprise existante est fortuite ».

**Le risque.** Le dépôt est public, et la démo sera en ligne. Quelqu'un peut lire une situation inventée comme une information vraie sur PepsiCo ou Nestlé. C'est un risque d'image, et peut-être de droit des marques, à faire valider par un juriste.

**À décider en groupe :**

| Option | Ce qu'on gagne | Ce qu'on perd |
|---|---|---|
| Remplacer les vraies marques par des noms inventés dans la démo en ligne (comme `demo_v2`) | Plus aucun risque de confusion | Un peu de travail : fiches, base ChromaDB, réponses pré-générées à refaire |
| Garder les noms, avec un bandeau « données fictives » visible sur chaque écran | Rien à changer dans les données | Le risque reste si une capture d'écran circule sans le bandeau |

**Mise à jour du 02/12 : données GOR d'Amir (`app-hackathon/web/data/gor`).** C'est ce jeu qu'il faut utiliser pour la démo. Ses 30 noms de comptes sont inventés pour la démo, mais certains ressemblent à des marques existantes (repéré par lecture, sans vérification juridique) :

| Nom de compte | Ressemblance | Risque |
|---|---|---|
| Lumea Skin | Proche de Philips Lumea (appareils d'épilation), secteur voisin | À renommer en priorité |
| FreshWave Beverages, Brisa Cuidado Personal, Animalia Foods | Noms déjà portés par des marques ou organisations d'autres secteurs | Faible |
| DermaNova Laboratories, Kaveri Dairy Foods, Dar Al Oud Parfums, EcoLiving Products | Noms courants, sans doute portés par de petites entreprises | Faible |

Le jeu appartient à Amir : le renommage lui est demandé avant toute diffusion hors de l'équipe. La question des vraies marques reste aussi ouverte pour les anciennes fiches de `ia/donnees/`.

## 4. Modèles et logiciels

| Élément | Rôle | Licence | Source |
|---|---|---|---|
| `qwen2.5:1.5b` (Qwen2.5-1.5B-Instruct) | Rédige les questions (pré-génération) | Apache 2.0 | [Fiche du modèle](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) |
| `nomic-embed-text` | Calcule les vecteurs de la recherche | Apache 2.0 | [Fiche Ollama](https://ollama.com/library/nomic-embed-text) |
| ChromaDB 1.5 | Base vectorielle | Apache 2.0 | Métadonnées du paquet installé |
| FastAPI, Pydantic, bibliothèque Python `ollama` | API | MIT | Métadonnées des paquets installés |
| Uvicorn | Serveur de l'API | BSD-3-Clause | Métadonnées du paquet installé |

Apache 2.0 et MIT permettent l'usage commercial. Elles demandent de garder la licence et les mentions si on redistribue le logiciel. Les modèles ne sont pas dans le dépôt : chacun les télécharge avec `ollama pull`. On ne les redistribue donc pas.

## 5. Ce que la nouvelle architecture change pour le RGPD

**Ce qui s'améliore.** En ligne, il n'y a plus aucun LLM : les réponses sont générées à l'avance sur le PC de l'équipe, puis relues. Aucune donnée client n'est envoyée à un service d'IA en ligne.

**Ce qui change.** Les données ne sont plus seulement sur un PC : elles passent chez des hébergeurs. Avec des données fictives, ce n'est pas un problème. Avec de vraies données, chaque hébergeur traiterait des données pour Givaudan :

| Hébergeur | Ce qu'il héberge | Point à régler avec de vraies données |
|---|---|---|
| Vercel | Front Next.js | Les fonctions tournent par défaut à Washington (`iad1`). On peut choisir Paris (`cdg1`) ou Francfort (`fra1`) ([documentation Vercel](https://vercel.com/docs/functions/configuring-functions/region)) |
| Render | Back FastAPI | Région Francfort disponible ; elle se choisit à la création et ne peut plus changer ensuite ([régions Render](https://render.com/docs/regions)). Contrat de sous-traitance (DPA) proposé par Render ([DPA](https://render.com/dpa)) |
| Supabase (si choisi pour PostgreSQL) | Base PostgreSQL | Choisir une région précise de l'UE : Francfort, Irlande ou Paris. La région générale « Europe » inclut Londres et Zurich, hors UE ([régions Supabase](https://supabase.com/regions)). DPA proposé ([DPA](https://supabase.com/legal/customer-resources/data-processing-addendum)) |

Ces hébergeurs sont des sociétés américaines. Avec de vraies données, le DPO devra évaluer les transferts hors de l'UE, même si les serveurs sont en Europe.

**Droit à l'effacement : une copie de plus.** `RGPD.md` liste les copies d'une note : fichier source, `chroma_db/`, journal. S'y ajoutent les réponses pré-générées : le fichier `reponses_precalculees.json` et la table `reponses_precalculees`, avec ses sauvegardes. Supprimer une fiche oblige à supprimer aussi ses réponses pré-générées. Le journal ne contient aucun texte : rien à y effacer, sauf l'identifiant du client si on le demande.

**Le widget Salesforce.** Dans l'outil réel, les données viendraient de Salesforce, que Givaudan utilise déjà. Le widget ne doit copier que ce dont il a besoin (minimisation). À détailler quand Product aura envoyé le fonctionnement du widget.

## 6. Le règlement européen sur l'IA (AI Act, règlement (UE) 2024/1689)

**Le prototype n'est pas concerné.** Le règlement ne s'applique pas aux activités de recherche, d'essai et de développement avant la mise sur le marché ou la mise en service. Attention : les essais en conditions réelles ne sont pas couverts par cette exclusion (article 2, paragraphe 8, [AI Act Service Desk](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-2)). Pour rester dans cette exclusion, le test utilisateur du vendredi se fait avec des données fictives et il est présenté comme une démo.

**L'outil réel ne serait pas « à haut risque », à une condition.** L'annexe III classe à haut risque, dans le domaine de l'emploi, les systèmes qui surveillent ou évaluent la performance et le comportement des personnes au travail ([annexe III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3)). Notre outil aide à préparer un rendez-vous ; il n'évalue pas les commerciaux. **Il ne faut donc jamais l'utiliser pour noter les commerciaux.** C'est une raison de plus pour que le journal ne contienne pas d'identifiant de commercial.

**Transparence : l'article 50.** Il s'applique depuis le 2 août 2026. Le règlement « omnibus numérique » (UE) 2026/1744, en vigueur depuis le 27 juillet 2026, a repoussé les règles sur le haut risque au 2 décembre 2027 et au 2 août 2028, mais pas l'article 50 ([analyse](https://www.praxikon.com/en/ai-act/artikel/50)). Deux obligations nous concernent :

| Obligation | Ce que fait déjà le prototype |
|---|---|
| Informer les personnes qu'elles interagissent avec une IA, sauf si c'est évident (paragraphe 1) | Bandeau de démo et phrase de provenance sous chaque réponse (`TRACABILITE.md`, section 5) |
| Le fournisseur d'un système qui génère du texte marque ce texte dans un format lisible par machine, pour qu'on le reconnaisse comme généré par une IA (paragraphe 2) | Chaque réponse garde `source`, `model` et `origine` de chaque question (`TRACABILITE.md`, section 4) |

C'est une piste, pas une preuve de conformité : la Commission a publié des lignes directrices sur l'article 50, que le juridique de Givaudan devra appliquer.

## 7. Avant de passer à de vraies données

| # | À faire | Qui |
|---|---|---|
| 1 | Valider la base légale et les durées de conservation (`RGPD.md`, sections 3 et 4) | DPO de Givaudan |
| 2 | Choisir des régions de l'UE pour Vercel, Render et la base, et accepter les DPA | Tech, avec le DPO |
| 3 | Évaluer les transferts vers des sociétés américaines | DPO |
| 4 | Décider des noms de vraies marques (section 3) | Groupe |
| 5 | Clé d'accès sur l'API et accès limité au domaine du front (`RGPD.md`, écart 3) | Tech |
| 6 | Procédure d'effacement qui couvre toutes les copies, réponses pré-générées comprises | Data et Tech |
| 7 | Écrire noir sur blanc que l'outil ne sert pas à évaluer les commerciaux | Product |
| 8 | Vérifier le marquage des textes générés (article 50) | Juridique de Givaudan |
| 9 | Valider l'environnement IA autorisé et les données qu'on peut lui envoyer (GOR V3, §9.3 et §11) | Sécurité de Givaudan |
| 10 | Valider chaque source externe avant de l'ajouter (licence, conditions d'utilisation) ; pas de réseaux sociaux sans validation juridique (GOR V3, §6.2) | Juridique et Data |

## 8. Réponses courtes pour le jury

- **« Vos données sont-elles réelles ? »** Les clients et les rendez-vous sont fictifs. Les tendances de marché, le prix du sucre et la réglementation viennent de 3 sources ouvertes, plus le rapport public de Givaudan. Chaque source est citée avec sa licence.
- **« Avez-vous le droit d'utiliser ces sources ? »** Oui, on a vérifié la licence de chacune, et refusé celles qui interdisent l'usage commercial ou n'ont pas de licence claire.
- **« Et les données personnelles ? »** Aucune donnée réelle : les noms de commerciaux et de contacts du jeu V3 sont inventés. En production, les contacts seraient des données personnelles : on n'afficherait que ceux que le commercial a le droit de voir dans Salesforce, sans aucun profilage. Le journal ne garde aucun texte.
- **« L'IA envoie-t-elle des données à l'extérieur ? »** Non. Le modèle tourne sur notre PC, et en ligne il n'y a plus de modèle : seulement des réponses générées à l'avance et relues.
- **« Vos données GOR sont-elles réelles ? »** Non. Ce sont les données de démonstration du document Product DATA V3 et des 20 fiches existantes de l'app : toutes les lignes portent `is_simulated: true`. Un contrôle indépendant (`data/gor/controle_data_v3.py`) vérifie qu'elles disent bien ce que le Product a écrit. Les noms de comptes sont inventés, mais quelques-uns ressemblent à des marques existantes (Lumea Skin surtout) : leur renommage est demandé à Amir avant toute diffusion hors de l'équipe (section 3).
- **« Qui voit les contacts et les briefs ? »** Seulement le commercial propriétaire du compte. Un autre commercial reçoit un refus (403), et un contact inactif ou non autorisé n'est jamais montré, ni dans l'API ni dans un brief. C'est testé (`SECURITE_LLM.md`, tests 6 et 7). Limite de la démo : l'identité du commercial est déclarée, pas vérifiée ; en production, elle viendrait de la connexion Salesforce.
- **« Que faudrait-il pour un vrai déploiement ? »** La liste de la section 7 : hébergement en Europe, contrats avec les hébergeurs, validation du DPO, et la règle de ne pas évaluer les commerciaux avec l'outil.

## 9. Ce que la spécification V3 change (02/12)

La V3 (« GOR — Spécifications V3.0 » et « GOR — Réponses DATA ») renforce la traçabilité et ajoute des contacts. Voici ce que ça implique pour la conformité.

| Exigence V3 | Ce que ça veut dire pour nous | Où c'est contrôlé |
|---|---|---|
| Chaque phrase factuelle est reliée à une preuve, sinon marquée comme hypothèse (§9.3) | Une recommandation sans preuve est refusée | `verifier_recommandation`, dans `data/gor/tracabilite.py` (branche `data/ossama-gor-v3`) |
| Les droits d'accès sont respectés jusqu'à l'affichage (§0.7, §11) | Preuves et contacts filtrés pour chaque commercial | `preuve_visible`, `contacts_visibles` |
| Les contacts sont dans une entité séparée (Réponses DATA, §7) | En production, nom et e-mail professionnel sont des données personnelles : on garde le minimum, sans profilage ni centres d'intérêt | Règle de la Data |
| Réseaux sociaux, contenus payants et bases tierces seulement après validation juridique, sécurité et licence (§6.2) | Aucun signal de ce type dans nos données | — |
| Les sources externes sont datées, sourcées et sous licence (§6.2, §11) | Un signal sans URL, sans date ou sans fiabilité n'est pas notifié | `verifier_signal`, `est_notifiable` |
| L'environnement IA est approuvé par Givaudan (§9.3) | En démo, Ollama tourne en local ; en production, c'est à valider | Section 7, ligne 9 |
| Accès, générations et décisions sont tracés (§11) | Journal des appels aujourd'hui ; `AuditEvent` prévu | `docs/TRACABILITE.md`, sections 3 et 7 |

Si un jour GOR prépare des prises de contact par e-mail vers des professionnels, l'intérêt légitime est possible seulement si le message a un rapport avec la profession de la personne, et celle-ci doit pouvoir s'opposer simplement et gratuitement ([CNIL](https://www.cnil.fr/fr/la-prospection-commerciale-par-sms-mms), consulté le 02/12/2026). Ce point est un repère, pas un avis juridique.
