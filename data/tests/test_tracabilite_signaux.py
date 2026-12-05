"""Traçabilité des signaux de data/demo_v2 (mission O3, docs/TRACABILITE.md).

Lancer : pytest data/tests/test_tracabilite_signaux.py
"""

import importlib.util
import json
import re
from datetime import date
from pathlib import Path

DOSSIER = Path(__file__).resolve().parents[1] / "demo_v2"
CHEMIN_LOCAL = re.compile(r"\b[A-Za-z]:[/\\]")  # D:/… ou C:\… : un disque que les autres n'ont pas


def lire(nom):
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def charger_justification():
    spec = importlib.util.spec_from_file_location("justification", DOSSIER / "justification.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SIGNAUX = lire("signals.json")
OPPORTUNITES = lire("opportunities.json")


def test_aucune_source_sur_un_disque_local():
    for s in SIGNAUX:
        assert not CHEMIN_LOCAL.search(s["source_ref"] or ""), s["id"]


def test_chaque_source_reelle_peut_etre_ouverte():
    """Une source réelle donne une adresse web ou un fichier du dépôt, pas seulement un titre."""
    for s in SIGNAUX:
        if s["is_real_source"]:
            ref = s["source_ref"]
            assert "https://" in ref or ref.startswith("data/"), s["id"]


def test_tendance_ancienne_signalee_dans_pourquoi_maintenant():
    """Un signal de marché de plus d'un an avant le signal le plus récent est signalé comme ancien."""
    par_id = {s["id"]: s for s in SIGNAUX}
    for o in OPPORTUNITES:
        signaux = [s for s in SIGNAUX if s["opportunity_id"] == o["id"] and s["source_type"] != "regulation"]
        recent = max(date.fromisoformat(s["source_date"]) for s in signaux)
        for p in o["justification"]["why_now"][1:]:
            s = par_id[p["sources"][0]]
            ancien = (recent - date.fromisoformat(s["source_date"])).days > 365
            assert ("Donnée ancienne" in p["text"]) == ancien, (o["id"], s["id"])


def test_avertissement_age():
    j = charger_justification()
    recent = {"source_date": "2026-11-05"}
    assert j.avertissement_age({"source_date": "2022-12-31"}, recent).startswith(" Donnée ancienne")
    assert j.avertissement_age({"source_date": "2026-01-29"}, recent) == ""
    assert j.avertissement_age({"source_date": "2025-11-05"}, recent) == ""  # 365 jours pile : pas encore ancien
