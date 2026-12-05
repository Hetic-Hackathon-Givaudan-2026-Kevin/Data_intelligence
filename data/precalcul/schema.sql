-- Tables de traçabilité pour la base PostgreSQL de l'architecture du 30/11 (proposition Data).
-- Règles : docs/TRACABILITE.md, sections 3 et 4. Testé sur PostgreSQL 16.
--
-- reponses_precalculees : réponses du LLM générées à l'avance (data/precalcul/precalculer.py).
--   La base refuse elle-même une réponse sans origine (contraintes CHECK).
-- reponses_affichables : la seule vue que le front doit lire. Elle ne montre que les réponses relues.
-- journal_appels : une ligne par utilisation, sans aucun contenu (minimisation, docs/RGPD.md).

CREATE TABLE IF NOT EXISTS reponses_precalculees (
    id                text PRIMARY KEY,                 -- RP-<client_id>-<n>, jamais réutilisé
    route             text NOT NULL,                    -- /questions-client
    demande           jsonb NOT NULL,                   -- corps envoyé à l'API RAG : on peut rejouer l'appel
    client_id         text NOT NULL,
    client            text NOT NULL,
    questions         jsonb NOT NULL,                   -- 3 × {question, objectif, information_recherchee, origine, justifiee_par}
    source            text NOT NULL CHECK (source IN ('modele', 'mixte', 'simule')),
    model             text,                             -- NULL seulement si source = simule
    duree_s           numeric CHECK (duree_s >= 0),
    extraits          jsonb NOT NULL,                   -- sections de la fiche données au modèle
    modele_embeddings text NOT NULL,
    genere_le         timestamptz NOT NULL,
    statut            text NOT NULL DEFAULT 'a_verifier' CHECK (statut IN ('a_verifier', 'validee', 'rejetee')),
    verifie_par       text CHECK (verifie_par IN ('Data', 'Tech', 'Product', 'Business')),  -- un rôle, jamais un nom
    verifie_le        timestamptz,
    commentaire       text,
    CONSTRAINT r2_model_selon_source CHECK ((source = 'simule') = (model IS NULL)),
    CONSTRAINT r3_trois_questions CHECK (jsonb_typeof(questions) = 'array' AND jsonb_array_length(questions) = 3),
    CONSTRAINT r4_au_moins_un_extrait CHECK (jsonb_typeof(extraits) = 'array' AND jsonb_array_length(extraits) >= 1),
    CONSTRAINT r6_validee_relue CHECK (statut <> 'validee' OR (verifie_par IS NOT NULL AND verifie_le IS NOT NULL))
);

-- R8 : au plus une réponse validée par client et par route (celle que le front montre)
CREATE UNIQUE INDEX IF NOT EXISTS r8_une_validee_par_client
    ON reponses_precalculees (route, client_id) WHERE statut = 'validee';

CREATE OR REPLACE VIEW reponses_affichables AS
SELECT id, route, client_id, client, questions, source, model, duree_s, extraits,
       genere_le, verifie_par, verifie_le
FROM reponses_precalculees
WHERE statut = 'validee';

CREATE TABLE IF NOT EXISTS journal_appels (
    id          bigserial PRIMARY KEY,
    date        timestamptz NOT NULL DEFAULT now(),
    route       text NOT NULL,
    client_id   text,                                   -- identifiant, jamais le nom d'une personne
    reponse_id  text REFERENCES reponses_precalculees (id),  -- quelle réponse pré-générée a été servie
    model       text,
    source      text,                                   -- modele, mixte, simule, donnees, rules_v1, llm_v2, cache
    duree_s     numeric,
    code        integer NOT NULL
);
