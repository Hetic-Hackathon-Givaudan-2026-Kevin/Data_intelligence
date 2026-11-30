"""Contrôle de traçabilité des réponses pré-générées (docs/TRACABILITE.md, section 4).

Le LLM est trop lent pour la démo en ligne (34 s en moyenne, 50 s au pire) : ses réponses
sont générées à l'avance par precalculer.py, puis relues par l'équipe. Ce script refuse
toute réponse dont on ne pourrait pas dire d'où elle vient.

Lancer depuis la racine du dépôt :
    python data/precalcul/verifier_cache.py data/precalcul/reponses_precalculees.json
    python data/precalcul/verifier_cache.py <fichier> --demo           # avant la démo : tout doit être relu
    python data/precalcul/verifier_cache.py <fichier> --sql cache.sql  # INSERT pour PostgreSQL (schema.sql)

Règles (numérotées comme dans docs/TRACABILITE.md) :
    R1  Tous les champs de traçabilité sont présents.
    R2  `source` vaut modele, mixte ou simule, et colle avec `model` et l'origine des questions.
    R3  3 questions, chacune finit par « ? », origine modele ou prepare.
    R4  Au moins un extrait de la fiche, avec section, texte et score.
    R5  Dates au format ISO 8601 avec fuseau horaire.
    R6  Une réponse validée dit qui l'a relue, quand, et quel passage de la fiche justifie chaque question.
    R7  `verifie_par` est un rôle d'équipe, jamais le nom d'une personne (RGPD).
    R8  Identifiants uniques ; au plus une réponse validée par client et par route.
    R9  (--demo) Plus aucune réponse « à vérifier », et au moins une réponse validée.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

FORMAT = "reponses_precalculees/1"
SOURCES = {"modele", "mixte", "simule"}
ORIGINES = {"modele", "prepare"}
STATUTS = {"a_verifier", "validee", "rejetee"}
ROLES = {"Data", "Tech", "Product", "Business"}
JUSTIF_PREPAREE = "fiche:questions_preparatoires"  # les questions du plan B viennent de la fiche client

CHAMPS = ("id", "route", "demande", "client_id", "client", "questions", "source", "model", "duree_s",
          "extraits", "modele_embeddings", "genere_le", "statut", "verifie_par", "verifie_le", "commentaire")
CHAMPS_QUESTION = ("question", "objectif", "information_recherchee", "origine", "justifiee_par")


def date_iso(valeur) -> bool:
    """Vrai si la valeur est une date ISO 8601 avec fuseau (ex. 2026-12-01T10:02:00+01:00)."""
    if not isinstance(valeur, str):
        return False
    try:
        return datetime.fromisoformat(valeur).tzinfo is not None
    except ValueError:
        return False


def verifier_reponse(r: dict) -> list[str]:
    """Erreurs d'une réponse, chacune préfixée par son identifiant et sa règle."""
    nom = r.get("id", "?")
    manquants = [c for c in CHAMPS if c not in r]
    if manquants:
        return [f"{nom} R1 champs manquants : {', '.join(manquants)}"]
    err = []

    questions = r["questions"] if isinstance(r["questions"], list) else []
    if len(questions) != 3:
        err.append(f"{nom} R3 il faut 3 questions, il y en a {len(questions)}")
    for i, q in enumerate(questions, 1):
        absents = [c for c in CHAMPS_QUESTION if c not in q]
        if absents:
            err.append(f"{nom} R1 question {i} : champs manquants : {', '.join(absents)}")
            continue
        if not str(q["question"]).strip().endswith("?"):
            err.append(f"{nom} R3 question {i} : ne finit pas par « ? »")
        if q["origine"] not in ORIGINES:
            err.append(f"{nom} R3 question {i} : origine « {q['origine']} » inconnue")

    origines = {q.get("origine") for q in questions}
    if r["source"] not in SOURCES:
        err.append(f"{nom} R2 source « {r['source']} » inconnue")
    elif r["source"] == "simule" and (r["model"] is not None or origines != {"prepare"}):
        err.append(f"{nom} R2 source simule : model doit être null et toutes les questions préparées")
    elif r["source"] == "modele" and (not r["model"] or origines != {"modele"}):
        err.append(f"{nom} R2 source modele : model obligatoire et 3 questions du modèle")
    elif r["source"] == "mixte" and (not r["model"] or origines != ORIGINES):
        err.append(f"{nom} R2 source mixte : model obligatoire, questions du modèle et préparées")

    extraits = r["extraits"] if isinstance(r["extraits"], list) else []
    if not extraits:
        err.append(f"{nom} R4 aucun extrait : on ne sait pas ce qui a été donné au modèle")
    for e in extraits:
        if not (isinstance(e, dict) and e.get("section") and str(e.get("texte", "")).strip()
                and isinstance(e.get("score"), (int, float))):
            err.append(f"{nom} R4 extrait incomplet (section, texte et score obligatoires)")
            break

    if not date_iso(r["genere_le"]):
        err.append(f"{nom} R5 genere_le n'est pas une date ISO avec fuseau : {r['genere_le']!r}")

    if r["statut"] not in STATUTS:
        err.append(f"{nom} R6 statut « {r['statut']} » inconnu")
    if r["verifie_par"] is not None and r["verifie_par"] not in ROLES:
        err.append(f"{nom} R7 verifie_par doit être un rôle ({', '.join(sorted(ROLES))}), pas un nom")
    if r["statut"] == "validee":
        if r["verifie_par"] is None:
            err.append(f"{nom} R6 réponse validée sans verifie_par")
        if not date_iso(r["verifie_le"]):
            err.append(f"{nom} R6 réponse validée sans verifie_le (date ISO avec fuseau)")
        sections = {e.get("section") for e in extraits if isinstance(e, dict)}
        for i, q in enumerate(questions, 1):
            j = q.get("justifiee_par")
            if q.get("origine") == "prepare" and j != JUSTIF_PREPAREE:
                err.append(f"{nom} R6 question {i} : une question préparée est justifiée par « {JUSTIF_PREPAREE} »")
            elif q.get("origine") == "modele" and j not in sections:
                err.append(f"{nom} R6 question {i} : justifiee_par doit être une section des extraits "
                           f"({', '.join(sorted(s for s in sections if s))})")
    return err


def verifier(donnees: dict, demo: bool = False) -> list[str]:
    """Erreurs du fichier entier (liste vide = tout est traçable)."""
    if donnees.get("format") != FORMAT:
        return [f"format attendu « {FORMAT} », trouvé « {donnees.get('format')} »"]
    reponses = donnees.get("reponses", [])
    err = [e for r in reponses for e in verifier_reponse(r)]

    ids = [r.get("id") for r in reponses]
    for doublon in sorted({i for i in ids if ids.count(i) > 1}, key=str):
        err.append(f"{doublon} R8 identifiant en double")
    validees = [(r.get("route"), r.get("client_id")) for r in reponses if r.get("statut") == "validee"]
    for route, client in sorted({v for v in validees if validees.count(v) > 1}, key=str):
        err.append(f"client {client} R8 plusieurs réponses validées pour {route} : une seule doit être montrée")

    if demo:
        a_relire = [r.get("id") for r in reponses if r.get("statut") == "a_verifier"]
        if a_relire:
            err.append(f"R9 réponses encore à vérifier avant la démo : {', '.join(map(str, a_relire))}")
        if not validees:
            err.append("R9 aucune réponse validée : la démo n'aurait rien à montrer")
    return err


def libelle(r: dict) -> str:
    """Phrase de provenance à afficher sous la réponse (bandeau « démo »)."""
    quand = datetime.fromisoformat(r["genere_le"]).strftime("%d/%m/%Y à %H:%M")
    par = {"modele": f"par le modèle {r['model']}",
           "mixte": f"par le modèle {r['model']}, complétée par des questions préparées par l'équipe Data",
           "simule": "à partir des questions préparées par l'équipe Data (sans modèle)"}[r["source"]]
    phrase = f"Réponse pré-générée le {quand} {par}, à partir de {len(r['extraits'])} extraits de la fiche client."
    if r["statut"] == "validee":
        phrase += f" Relue par l'équipe {r['verifie_par']} le {datetime.fromisoformat(r['verifie_le']).strftime('%d/%m/%Y')}."
    else:
        phrase += " Pas encore relue."
    return phrase + " Démo : réponse préparée à l'avance, pas générée en direct."


def sql_texte(v) -> str:
    if v is None:
        return "NULL"
    return "'" + str(v).replace("'", "''") + "'"


def sql_json(v) -> str:
    return sql_texte(json.dumps(v, ensure_ascii=False)) + "::jsonb"


def vers_sql(donnees: dict) -> str:
    """INSERT (ou mise à jour) de toutes les réponses dans la table reponses_precalculees."""
    lignes = ["-- Généré par data/precalcul/verifier_cache.py. À lancer après schema.sql.", "BEGIN;"]
    for r in donnees["reponses"]:
        valeurs = ", ".join([
            sql_texte(r["id"]), sql_texte(r["route"]), sql_json(r["demande"]), sql_texte(r["client_id"]),
            sql_texte(r["client"]), sql_json(r["questions"]), sql_texte(r["source"]), sql_texte(r["model"]),
            "NULL" if r["duree_s"] is None else repr(float(r["duree_s"])), sql_json(r["extraits"]),
            sql_texte(r["modele_embeddings"]), sql_texte(r["genere_le"]), sql_texte(r["statut"]),
            sql_texte(r["verifie_par"]), sql_texte(r["verifie_le"]), sql_texte(r["commentaire"]),
        ])
        lignes.append(
            "INSERT INTO reponses_precalculees (id, route, demande, client_id, client, questions, source, model, "
            "duree_s, extraits, modele_embeddings, genere_le, statut, verifie_par, verifie_le, commentaire)\n"
            f"VALUES ({valeurs})\n"
            "ON CONFLICT (id) DO UPDATE SET statut = EXCLUDED.statut, questions = EXCLUDED.questions, "
            "verifie_par = EXCLUDED.verifie_par, verifie_le = EXCLUDED.verifie_le, commentaire = EXCLUDED.commentaire;")
    lignes.append("COMMIT;")
    return "\n".join(lignes) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Contrôle de traçabilité des réponses pré-générées.")
    p.add_argument("fichier", type=Path)
    p.add_argument("--demo", action="store_true", help="exige que tout soit relu (avant la démo)")
    p.add_argument("--sql", type=Path, help="écrit les INSERT PostgreSQL dans ce fichier")
    args = p.parse_args(argv)

    donnees = json.loads(args.fichier.read_text(encoding="utf-8"))
    erreurs = verifier(donnees, demo=args.demo)
    reponses = donnees.get("reponses", [])
    compte = {s: sum(r.get("statut") == s for r in reponses) for s in sorted(STATUTS)}
    print(f"{len(reponses)} réponses : " + ", ".join(f"{n} {s}" for s, n in compte.items()))
    for e in erreurs:
        print("  ERREUR", e)
    if erreurs:
        print(f"{len(erreurs)} erreur(s) : corrige le fichier avant de le donner à Tech.")
        return 1
    print("Traçabilité OK.")
    if args.sql:
        args.sql.write_text(vers_sql(donnees), encoding="utf-8")
        print(f"SQL écrit dans {args.sql}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
