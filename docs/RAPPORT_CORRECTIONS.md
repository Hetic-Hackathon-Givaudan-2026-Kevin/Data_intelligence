# Rapport des corrections – 28/11/2026

Ossama · Branche `data/ossama-semaine2` · À discuter en groupe le 29/11/2026.

Sur les 12 problèmes relevés par les missions O1 à O4, **2 sont corrigés dans ce dépôt**, **6 ont un correctif prêt** pour le code d'Amir ou de Tech, et **4 demandent une décision du groupe** (ou du DPO). Tout reste sur cette branche : rien n'a été envoyé sur les dépôts d'Amir ni de Tech, et aucune demande de fusion n'est ouverte.

## 1. Où en est chaque problème

La numérotation reprend le tableau des problèmes du rapport de la semaine 2.

| # | Problème | État au 28/11 | Où |
|---|---|---|---|
| 1 | API RAG sans clé, ouverte à tous les sites, exposée par ngrok | Correctif prêt | `propositions/api-rag/` |
| 2 | Nom du responsable commercial envoyé au LLM | **Corrigé** à la source (données de ce dépôt) ; correctif prêt pour l'API RAG | `ia/donnees/`, `fiches_clients/`, `propositions/api-rag/` |
| 3 | 10 noms de personnes dans l'application de Tech | Correctif prêt | `propositions/app-tech/` |
| 4 | Le message 404 liste tous les clients | Correctif prêt | `propositions/api-rag/` |
| 5 | Tech et Data n'utilisent pas les mêmes noms ni les mêmes valeurs | Correctif prêt (module de correspondance) ; 3 valeurs à trancher avec Kevin | `propositions/app-tech/` |
| 6 | Une donnée supprimée reste dans ChromaDB | Correctif prêt | `propositions/api-rag/` |
| 7 | Rien n'empêche d'écrire une donnée sensible dans les notes | À décider en groupe | Section 4 |
| 8 | Le texte tapé est répété dans le message 404 | Correctif prêt pour l'API RAG ; **vérifié sans risque** côté Tech (React affiche tout en texte) | `propositions/api-rag/` |
| 9 | On ne sait pas de quel extrait vient chaque question | À décider avec Amir (changerait la consigne du modèle) | Section 4 |
| 10 | L'API V1 est moins traçable que la v2 | À décider en groupe : aligner la V1, ou montrer la v2 au jury | Section 4 |
| 11 | 7 signaux incomplets | **Corrigé pour 5** (S-02, S-05, S-08, S-09, S-11) ; S-01, S-04, S-07 restent fictifs, sans référence | `data/demo_v2/` |
| 12 | Durées de conservation non fixées | Décision du DPO de Givaudan | `docs/RGPD.md` |

## 2. Ce qui a été fait

### Dans ce dépôt (`Data_intelligence`)

| Commit | Ce qui change | Vérification |
|---|---|---|
| RGPD : rôles à la place des noms | Les 10 noms du champ `account_manager` deviennent « KAM A (fictif) » … « KAM J (fictif) », la même lettre pour la même personne. Fichiers : `ia/donnees/clients.json`, `fiches_clients/fiches_clients.json`, `fiches_clients/document_central.md`, modèle de fiche | `build_fiches.py` régénère exactement le fichier corrigé ; 12 tests de l'API V1 réussis |
| Traçabilité : signaux corrigés | S-09 : adresse publique du rapport Givaudan 2025. S-08, S-11 : plus de chemin vers un disque local. S-02, S-05 : « pourquoi maintenant » les signale comme « donnée ancienne » (plus d'un an avant le signal le plus récent). Jeu régénéré par `generer_demo_v2.py` | 4 tests ajoutés (`data/tests/test_tracabilite_signaux.py`) ; **312 tests réussis** ; `verifier_jeu.py` : 7/7 |
| Propositions pour l'API RAG et l'application de Tech | Dossier `propositions/` (détail ci-dessous). Mise à jour signalée dans `RGPD.md`, `TRACABILITE.md` et `DICTIONNAIRE_DONNEES.md` | Les deux correctifs s'appliquent sans conflit sur des copies neuves des dépôts |

### Propositions pour le code d'Amir et de Tech

| Dossier | Ce que contient le correctif | Vérification |
|---|---|---|
| `propositions/api-rag/` (dépôt `Gr03-Marvels-MD4`) | Clé d'accès `API_KEY` (en-tête `x-api-key`, sauf `/health`) ; sites autorisés `CORS_ORIGINS` ; message 404 neutre ; nettoyage des morceaux disparus dans ChromaDB ; rôles à la place des noms ; questions citant un autre client écartées ; README mis à jour | 7 tests ajoutés : ils échouent sur le code actuel et passent avec le correctif. **23 tests réussis sur 23** |
| `propositions/app-tech/` (dépôt `app-hackathon`, branche `develop`) | Rôles à la place des noms dans `clients.json` ; module `web/lib/correspondance-data.ts` qui traduit les codes de la Data en valeurs de l'application | Vérification TypeScript stricte avec les réglages de Tech ; 10 conversions vérifiées |

Chaque dossier a une notice : ce qui change, comment l'appliquer (`git am`), ce qui reste à décider.

## 3. Ce que le groupe doit décider demain

- [ ] **API RAG :** Amir accepte-t-il le correctif ? Faut-il rendre la clé d'accès obligatoire, comme l'API V1, ou la garder optionnelle pour l'usage local ?
- [ ] **Application de Tech :** Kevin accepte-t-il le correctif ? Quelles valeurs retenir pour « En négociation », « projet » / « historique » et la complexité « à confirmer » ?
- [ ] **Données :** quel jeu de données sert de référence ? Aujourd'hui, la démo v2 de la Data (3 clients), l'application de Tech (12 clients) et les fiches de l'API RAG (6 clients) sont trois jeux différents.
- [ ] **API V1 :** l'aligner sur la v2 ou montrer la v2 au jury ?
- [ ] **Pegasus, Atlas, Salesforce :** que contiennent-ils ? Le dictionnaire de données repose sur une hypothèse.
- [ ] **Fusion :** une fois ces points tranchés, relecture croisée avec Evrad puis demande de fusion de `data/ossama-semaine2` dans `main`. Sa branche `data/evrad-semaine2` ne contient encore rien de nouveau.

## 4. Améliorations proposées pour le projet

| Amélioration | Ce qu'elle apporte | Effort estimé |
|---|---|---|
| **Brancher l'application de Tech sur l'API v2**, avec le module de correspondance | Une seule source de données ; la justification, la traçabilité et le compte rendu de la Data deviennent visibles à l'écran | Moyen |
| **Un seul jeu de données partagé** par les trois briques | Fin des écarts entre écrans, fiches RAG et démo ; tests et démo cohérents | Moyen |
| **Journal des appels** (`TRACABILITE.md`, section 3) | Répondre à « d'où vient ce résultat ? » ; mesurer la part de plan B et le temps de réponse pour le jury | Faible |
| **Contrôle des notes libres** avant l'enregistrement : signaler les mots à risque (santé, vie privée, opinions) | Respect de l'article 9 du RGPD (problème 7) | Faible |
| **Lien question → section de la fiche** dans l'API RAG | Le commercial voit d'où vient chaque question (problème 9) | Moyen, à tester avec le petit modèle |
| **Répéter les tests de sécurité et de génération** (10 essais au lieu d'un, avec `evaluer.py`) | Des chiffres plus solides pour le jury (taux de plan B, temps moyen) | Faible |
| **Une page « confiance » dans la démo** : IA locale, sans Internet, sans nom de personne, avec les preuves de `SECURITE_LLM.md` | Répondre d'avance à la question du jury sur la sécurité | Faible |

## 5. Notes

- Sur le PC d'Ossama, le terminal Linux de Claude n'a pas pu démarrer : il faut jusqu'à 17 Go d'espace disque libre. Les fichiers ont été écrits directement, et les commandes Git passent par Git Bash.
- Le doublon de l'API RAG dans `C:\Users\Pc\Gr03-Marvels-MD4` est toujours là ; la bonne copie est dans `Desktop\Marvel`.
