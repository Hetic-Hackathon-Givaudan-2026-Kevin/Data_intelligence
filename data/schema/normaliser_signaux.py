"""Lit les deux fichiers de signaux et les écrit dans un seul format commun.

Usage, depuis la racine du repo :
    python data/schema/normaliser_signaux.py

Lit   : ia/donnees/signals.json (API V1, valeurs en français, sans client_id)
        data/demo_v2/signals.json (demo_v2, valeurs en anglais, client C-01 à C-03)
Écrit : data/schema/signaux_unifies.json (format décrit dans signal.schema.json)

Les fichiers d'origine ne sont PAS modifiés : l'API de Kevin (ia/main.py) et la détection
(data/demo_v2) continuent de lire leur propre fichier. Ce fichier commun sert aux nouveaux
traitements (enrichissement, table thèmes ↔ secteurs, fiches).
"""

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
DOSSIER = RACINE / "data" / "schema"
VOCABULAIRE = json.loads((DOSSIER / "vocabulaire_signaux.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((DOSSIER / "signal.schema.json").read_text(encoding="utf-8"))
SORTIE = DOSSIER / "signaux_unifies.json"

SOURCES = {
    "api_v1": RACINE / "ia" / "donnees" / "signals.json",
    "demo_v2": RACINE / "data" / "demo_v2" / "signals.json",
}
OPPORTUNITES_V1 = RACINE / "ia" / "donnees" / "opportunities.json"
CLIENTS_V1 = RACINE / "ia" / "donnees" / "clients.json"


def lire(chemin):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def table_inverse(champ, origine):
    """{valeur d'origine: code commun} pour un champ et une origine."""
    return {v: code for code, info in VOCABULAIRE[champ].items() for v in info[origine]}


def traduire(champ, valeur, origine, id_signal):
    table = table_inverse(champ, origine)
    if valeur not in table:
        raise ValueError(f"{origine}:{id_signal} : {champ} = {valeur!r} absent de vocabulaire_signaux.json")
    return table[valeur]


def depuis_api_v1(s, client_par_opportunite):
    return {
        "id": f"api_v1:{s['id']}", "origine": "api_v1", "id_origine": s["id"],
        "opportunity_id": s.get("opportunity_id"),
        "client_id": client_par_opportunite.get(s.get("opportunity_id")),
        "description": s["description"],
        "source_type": traduire("source_type", s["source_type"], "api_v1", s["id"]),
        "source_date": s["source_date"],
        "confidence": traduire("confidence", s["confidence"], "api_v1", s["id"]),
        "evidence_type": traduire("evidence_type", s["evidence_type"], "api_v1", s["id"]),
        "category": None, "is_real_source": False, "source_ref": None, "collected_at": None,
    }


def depuis_demo_v2(s):
    clients = VOCABULAIRE["client_id_demo_v2"]
    if s.get("client_id") and s["client_id"] not in clients:
        raise ValueError(f"demo_v2:{s['id']} : client {s['client_id']} sans correspondance dans vocabulaire_signaux.json")
    return {
        "id": f"demo_v2:{s['id']}", "origine": "demo_v2", "id_origine": s["id"],
        "opportunity_id": s.get("opportunity_id"),
        "client_id": clients.get(s["client_id"]) if s.get("client_id") else None,
        "description": s["description"],
        "source_type": traduire("source_type", s["source_type"], "demo_v2", s["id"]),
        "source_date": s["source_date"],
        "confidence": traduire("confidence", s["confidence"], "demo_v2", s["id"]),
        "evidence_type": traduire("evidence_type", s["evidence_type"], "demo_v2", s["id"]),
        "category": s.get("category"), "is_real_source": bool(s.get("is_real_source")),
        "source_ref": s.get("source_ref"), "collected_at": None,
    }


def erreurs_schema(signal):
    """Contrôle sans dépendance externe : champs, types, valeurs permises (miroir de signal.schema.json)."""
    erreurs, props = [], SCHEMA["properties"]
    manquants = set(SCHEMA["required"]) - set(signal)
    en_trop = set(signal) - set(props)
    erreurs += [f"champ manquant : {c}" for c in sorted(manquants)]
    erreurs += [f"champ inconnu : {c}" for c in sorted(en_trop)]
    types = {"string": str, "boolean": bool, "null": type(None)}
    for champ, regle in props.items():
        if champ not in signal:
            continue
        v = signal[champ]
        if "enum" in regle and v not in regle["enum"]:
            erreurs.append(f"{champ} = {v!r} hors liste")
        if "type" in regle:
            permis = regle["type"] if isinstance(regle["type"], list) else [regle["type"]]
            if not isinstance(v, tuple(types[t] for t in permis)):
                erreurs.append(f"{champ} : type {type(v).__name__} au lieu de {permis}")
        if "pattern" in regle and isinstance(v, str) and not re.match(regle["pattern"], v):
            erreurs.append(f"{champ} = {v!r} au mauvais format")
        if regle.get("minLength") and isinstance(v, str) and len(v.strip()) < regle["minLength"]:
            erreurs.append(f"{champ} vide")
    return erreurs


def construire():
    client_par_opportunite = {o["id"]: o["client_id"] for o in lire(OPPORTUNITES_V1)}
    signaux = [depuis_api_v1(s, client_par_opportunite) for s in lire(SOURCES["api_v1"])]
    signaux += [depuis_demo_v2(s) for s in lire(SOURCES["demo_v2"])]
    clients = {c["id"] for c in lire(CLIENTS_V1)}
    problemes = []
    for s in signaux:
        problemes += [f"{s['id']} : {e}" for e in erreurs_schema(s)]
        if s["client_id"] is not None and s["client_id"] not in clients:
            problemes.append(f"{s['id']} : client {s['client_id']} absent de ia/donnees/clients.json")
    ids = [s["id"] for s in signaux]
    problemes += [f"id en double : {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if problemes:
        raise ValueError("Signaux non conformes :\n- " + "\n- ".join(problemes))
    return signaux


def texte(signaux):
    return json.dumps(signaux, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    try:
        resultat = construire()
    except ValueError as erreur:
        sys.exit(str(erreur))
    SORTIE.write_text(texte(resultat), encoding="utf-8", newline="\n")
    par_origine = {o: sum(s["origine"] == o for s in resultat) for o in SOURCES}
    print(f"{len(resultat)} signaux écrits dans {SORTIE.relative_to(RACINE)} : {par_origine}")
