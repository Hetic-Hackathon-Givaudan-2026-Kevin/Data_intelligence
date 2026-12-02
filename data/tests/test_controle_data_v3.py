"""Tests du contrôle DATA V3 (data/gor/controle_data_v3.py).

Les tests qui lisent les données d'Amir sont sautés si le dossier app-hackathon/web/data/gor
est introuvable (donner son chemin avec GOR_DATA_DIR si besoin).
"""
import copy
import importlib.util
from pathlib import Path

import pytest

CHEMIN = Path(__file__).resolve().parents[1] / "gor" / "controle_data_v3.py"
spec = importlib.util.spec_from_file_location("controle_data_v3", CHEMIN)
cdv3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cdv3)

DOSSIER = cdv3.trouver_dossier()
avec_donnees = pytest.mark.skipif(DOSSIER is None, reason="données GOR d'Amir introuvables")


def test_valeurs_de_reference_du_pdf():
    valeurs = cdv3.charger_reference()
    assert len(valeurs) >= 290
    ids = {v["id"] for v in valeurs}
    assert {"ACC-001", "ACC-010", "PRJ-001", "PRJ-008", "SIG-003", "CON-006"} <= ids
    sig3 = {v["champ"]: v["valeur"] for v in valeurs if v["id"] == "SIG-003"}
    assert sig3["published_at"] == "2026-11-20"


def test_dossier_introuvable_code_2(tmp_path, monkeypatch):
    monkeypatch.delenv("GOR_DATA_DIR", raising=False)
    monkeypatch.setattr(cdv3, "trouver_dossier", lambda d=None: None)
    assert cdv3.main([]) == 2


@pytest.fixture
def jeu():
    return cdv3.charger(DOSSIER)


def ecarts(j):
    return [f"[{a}] {b}" for a, b in cdv3.controler(j, cdv3.charger_reference()).ecarts]


@avec_donnees
def test_le_controle_tourne_sur_les_donnees_d_amir(jeu):
    r = cdv3.controler(jeu, cdv3.charger_reference())
    assert len(r.ok) >= 8
    # Les seuls écarts admis aujourd'hui concernent les URL des signaux (question posée à Amir)
    for regle, detail in r.ecarts:
        assert "URL" in detail or "source_url" in detail, (regle, detail)


def _un(liste, cle, valeur):
    return next(x for x in liste if x[cle] == valeur)


@avec_donnees
@pytest.mark.parametrize("nom, modifier, attendu", [
    ("compte stratégique",
     lambda j: _un(j["accounts"], "account_id", "ACC-009").update(account_situation="STRATEGIC_CUSTOMER"), "STRATEGIC"),
    ("catégorie de blocage inconnue",
     lambda j: _un(j["projects"], "project_id", "PRJ-002").update(blocker_category="TASTE"), "blocage"),
    ("activité fausse",
     lambda j: _un(j["projects"], "project_id", "PRJ-004").update(activity_status="ACTIVE"), "activity_status"),
    ("besoin prêté à un prospect",
     lambda j: _un(j["accounts"], "account_id", "ACC-005").update(known_need="Arôme poulet"), "§10.6"),
    ("contact sans date de mise à jour",
     lambda j: _un(j["contacts"], "contact_id", "CON-001").update(last_updated_at=None), "last_updated_at"),
    ("preuve supprimée",
     lambda j: j["evidence"].remove(_un(j["evidence"], "evidence_id", "DOC-PRJ-001")), "introuvable"),
    ("brief pour un autre commercial",
     lambda j: _un(j["preparations"], "preparation_id", "PREP-001").update(user_id="USER-004"), "§7.4"),
    ("signal trop vieux",
     lambda j: _un(j["signals"], "signal_id", "SIG-005").update(published_at="2026-06-01"), "freshness"),
    ("valeur du PDF changée",
     lambda j: _un(j["accounts"], "account_id", "ACC-001").update(country="Belgique"), "ACC-001.country"),
    ("donnée non marquée simulée",
     lambda j: _un(j["projects"], "project_id", "PRJ-101").update(is_simulated=False), "simulées"),
])
def test_chaque_erreur_injectee_est_trouvee(jeu, nom, modifier, attendu):
    avant = set(ecarts(jeu))
    j = copy.deepcopy(jeu)
    modifier(j)
    nouveaux = set(ecarts(j)) - avant
    assert any(attendu in e for e in nouveaux), (nom, nouveaux)


@avec_donnees
def test_contact_inactif_cite_dans_un_brief(jeu):
    j = copy.deepcopy(jeu)
    b = _un(j["preparations"], "preparation_id", "PREP-005")
    b["structured_content"]["supporting_resources"] = ["Sophie Weber, Product Manager"]
    assert any("Sophie Weber" in e for e in ecarts(j))
