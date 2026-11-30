"""Registre des choix de données (data/registre/registre_choix.py, docs/REGISTRE_CHOIX_DONNEES.md).

Lancer : pytest data/tests/test_registre_choix.py
"""

import importlib.util
import json
import subprocess
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("registre_choix", RACINE / "data" / "registre" / "registre_choix.py")
reg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reg)
CHOIX = reg.REGISTRE


def fichiers_de_donnees():
    """Fichiers de données suivis par Git (JSON, CSV), sauf le registre lui-même."""
    sortie = subprocess.run(["git", "ls-files", "data", "ia"], cwd=RACINE, capture_output=True, text=True).stdout
    return {f for f in sortie.split() if f.endswith((".json", ".csv")) and not f.startswith("data/registre/")}


def test_identifiants_uniques_et_ordonnes():
    ids = [c["id"] for c in CHOIX]
    assert ids == [f"D-{i:02d}" for i in range(1, len(ids) + 1)]


def test_chaque_choix_est_complet():
    for c in CHOIX:
        for champ in ("theme", "element", "origine", "pourquoi", "limites", "statut"):
            assert c[champ].strip(), (c["id"], champ)
        assert c["nature"] in reg.NATURES, c["id"]
        assert c["alternatives_ecartees"], f"{c['id']} : dire ce qui a été écarté et pourquoi"
        assert all(a["option"].strip() and a["raison"].strip() for a in c["alternatives_ecartees"]), c["id"]
        assert c["preuves"], f"{c['id']} : citer au moins une preuve"


def test_fichiers_et_preuves_existent():
    for c in CHOIX:
        for chemin in c["fichiers"] + c["preuves"]:
            assert (RACINE / chemin).exists(), f"{c['id']} : {chemin} introuvable"


def test_aucun_fichier_de_donnees_sans_explication():
    couverts = {f for c in CHOIX for f in c["fichiers"]}
    orphelins = sorted(fichiers_de_donnees() - couverts)
    assert not orphelins, f"Fichiers de données absents du registre : {orphelins}"


def test_faq_renvoie_a_des_choix_existants():
    ids = {c["id"] for c in CHOIX}
    for q, cibles in reg.FAQ:
        assert cibles and set(cibles) <= ids, q


def test_json_et_markdown_a_jour():
    contenu = reg.construire()
    assert json.loads(reg.SORTIE_JSON.read_text(encoding="utf-8")) == contenu, "relancer registre_choix.py"
    assert reg.SORTIE_MD.read_text(encoding="utf-8").replace("\r\n", "\n") == reg.markdown(contenu), \
        "relancer registre_choix.py"
