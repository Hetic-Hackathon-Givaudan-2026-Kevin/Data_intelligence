# Contrôle des données GOR contre DATA V3

Dossier contrôlé : `app-hackathon/web/data/gor`. Date de calcul : 2026-12-02. Généré par `python data/gor/controle_data_v3.py --rapport`.

**9 règles respectées, 5 écarts, 6 points à signaler.**

| Résultat | Règle | Détail |
|---|---|---|
| Écart | §10.7 | SIG-003 : signal sans source, URL ou date de publication |
| Écart | §10.7 | SIG-004 : signal sans source, URL ou date de publication |
| Écart | §10.7 | SIG-005 : signal sans source, URL ou date de publication |
| Écart | GOR V3 §8.5 | OPP-004 repose seulement sur SIG-003, qui n'a pas d'URL vérifiable |
| Écart | valeurs du PDF | SIG-003.source_url : PDF "URL fictive dans l'environnement de démonstration" / données None |
| À signaler | §3.2 | 42 projets sur 46 sans last_activity_at, donc sans activity_status (ex. PRJ-006, PRJ-007, PRJ-101, PRJ-102) |
| À signaler | §3 | PRJ-001 est SUCCESSFUL et DORMANT : conforme au calcul du §3.2, mais le §3 dit qu'une réussite ancienne ne doit pas devenir « dormante » |
| À signaler | §5.2 | SIG-003 est VALIDATED mais validated_at est vide |
| À signaler | §5.2 | SIG-004 est VALIDATED mais validated_at est vide |
| À signaler | §5.2 | SIG-005 est VALIDATED mais validated_at est vide |
| À signaler | §9.1 | remplissage : comptes.last_updated_at 20/30, projets.last_updated_at 2/46, contacts.last_updated_at 10/10. Pas de created_at ni de statut de validation sur les comptes et projets (le PDF n'en donne pas) |
| Conforme | §1.2/§4 | 30 comptes : types, situations, relations, vues clients/prospects, pas de STRATEGIC |
| Conforme | §1.2 | chaque situation de compte est appuyée par ses projets |
| Conforme | §1.1 | 30 comptes dont la nutrition animale (ACC-005, ACC-006) |
| Conforme | §10.6 | aucun besoin attribué aux prospects |
| Conforme | §7 | aucune coordonnée de contact dans les comptes |
| Conforme | §3/§8/§10.4-5 | 46 projets : 18 champs du modèle §8, statuts, blocages, preuves des réussites, dates, activity_status recalculé au 2026-12-02 |
| Conforme | §7.1/§7.2 | 10 contacts : champs obligatoires, rôles, liens |
| Conforme | §6 | toutes les valeurs techniques sont en anglais UPPER_SNAKE_CASE |
| Conforme | données simulées | les 158 lignes portent is_simulated = true |
