"""Jeu d'évaluation de la détection des opportunités par spécialité (data/eval_detection).

Lancer : pytest data/tests/test_eval_detection.py
"""

import importlib.util
import json
from collections import Counter
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[1] / "eval_detection"
CATEGORIES = {"Nouvelle gamme", "Extension de gamme", "Nouvelle formulation", "Amélioration produit",
              "Optimisation", "Nouvelle référence"}
VRAIES_MARQUES = ["pepsico", "danone", "nestle", "nestlé", "coca", "unilever", "l'oreal", "l'oréal",
                  "procter", "givaudan"]


def charger(nom):
    spec = importlib.util.spec_from_file_location(nom, DOSSIER / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gen = charger("generer_jeu")
ev = charger("evaluer_detection")


def lire(nom):
    return json.loads((DOSSIER / f"{nom}.json").read_text(encoding="utf-8"))


def test_fichiers_a_jour_avec_le_generateur():
    for nom, contenu in zip(("clients", "projects", "signals", "attendu"), gen.construire()):
        assert lire(nom) == contenu, f"{nom}.json périmé : relancer generer_jeu.py"


def test_au_moins_trois_specialites_comparables():
    clients = lire("clients")
    par_spe = Counter(c["sector"] for c in clients)
    assert len(par_spe) >= 3
    assert min(par_spe.values()) >= 5
    attendu = lire("attendu")
    for spe in par_spe:
        cas = [a for a in attendu if a["specialite"] == spe]
        assert sum(len(a["opportunites"]) for a in cas) >= 5, spe
        assert sum(len(a["pieges"]) for a in cas) >= 3, spe


def test_attendu_coherent():
    signaux = {s["id"]: s for s in lire("signals")}
    for a in lire("attendu"):
        for o in a["opportunites"]:
            assert o["category"] in CATEGORIES
            assert o["status"] in {"detected", "to_qualify"}
            assert gen.TYPES_CAS[o["type_cas"]] == "positif"
            assert all(signaux[s]["pour_client"] == a["client_id"] for s in o["signal_ids"])
        for p in a["pieges"]:
            assert gen.TYPES_CAS[p["type_cas"]] == "piege"
            assert signaux[p["signal_id"]]["pour_client"] == a["client_id"]


def test_projets_cites_existent():
    projets = {p["id"]: p for p in lire("projects")}
    for s in lire("signals"):
        if s["source_ref"]:
            pid = s["source_ref"].split("projects.json#")[1]
            assert projets[pid]["client_id"] == s["pour_client"]


def test_aucune_vraie_marque():
    texte = json.dumps([lire("clients"), lire("projects"), lire("signals")], ensure_ascii=False).lower()
    assert not [m for m in VRAIES_MARQUES if m in texte]


def test_resultats_a_jour_avec_le_moteur():
    """Une règle modifiée change le score : relancer evaluer_detection.py et commiter le résultat."""
    frais = ev.evaluer()
    assert lire("resultats_detection")["global"] == frais["global"]


def test_cas_explicites_toujours_detectes():
    """Plancher de non-régression : quand le mot-clé de la règle est là, l'opportunité sort."""
    t = ev.evaluer()["par_type_de_cas"]["explicite"]
    assert t["ok"] == t["total"]


# --- Jeu de contrôle (écrit et figé avant de modifier les règles, 01/12) ---------------------------
CONTROLE = DOSSIER / "controle"
ctl = charger("generer_controle")


def test_controle_a_jour_avec_son_generateur():
    for nom, contenu in zip(("clients", "projects", "signals", "attendu"), ctl.construire()):
        assert lire_controle(nom) == contenu


def lire_controle(nom):
    return json.loads((CONTROLE / f"{nom}.json").read_text(encoding="utf-8"))


def test_controle_distinct_du_jeu_principal():
    """Aucune phrase de signal en commun : sinon le contrôle ne contrôle rien."""
    principal = {s["description"] for s in lire("signals")}
    assert not principal & {s["description"] for s in lire_controle("signals")}


def test_controle_aucune_vraie_marque():
    texte = json.dumps([lire_controle(n) for n in ("clients", "projects", "signals")], ensure_ascii=False).lower()
    assert not [m for m in VRAIES_MARQUES if m in texte]


def test_resultats_controle_a_jour_avec_le_moteur():
    assert lire_controle("resultats_detection")["global"] == ev.evaluer(CONTROLE)["global"]
