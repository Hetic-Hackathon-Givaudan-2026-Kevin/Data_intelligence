"""Tests des routes /gor/v1 (data/api/gor_v1.py) : lecture des données GOR V3.

Les données sont lues dans app-hackathon/web/data/gor (GOR_DATA_DIR ou recherche automatique).
Les tests sont sautés si ce dossier est introuvable ; ils comparent aux fichiers plutôt qu'à des
nombres écrits en dur.

Lancer : pytest data/tests/test_api_gor_v1.py  (demande fastapi et httpx, voir data/api/requirements.txt)
"""

import importlib.util
import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi", reason="fastapi absent : pip install -r data/api/requirements.txt")
pytest.importorskip("httpx", reason="httpx absent : pip install -r data/api/requirements.txt")
from fastapi.testclient import TestClient  # noqa: E402

DATA = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location("api_main_gor", DATA / "api" / "main.py")
api = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(api)
gor = api.gor_v1

DOSSIER = gor.trouver_dossier()
pytestmark = pytest.mark.skipif(DOSSIER is None, reason="données GOR introuvables (app-hackathon/web/data/gor)")


def lire(nom):
    return json.loads((DOSSIER / f"{nom}.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def client():
    gor.reinitialiser()
    yield TestClient(api.app)
    gor.reinitialiser()


def test_sante(client):
    corps = client.get("/gor/v1/sante").json()
    lignes = [x for n in gor.FICHIERS for x in lire(n)]
    assert corps == {
        "dossier": "/".join(DOSSIER.parts[-4:]),
        "comptes": len(lire("accounts")),
        "pistes": len(lire("opportunities")),
        "briefs": len(lire("preparations")),
        "donnees_simulees": all(x.get("is_simulated") is True for x in lignes),
    }
    assert corps["dossier"].endswith(("web/data/gor", "data/gor/donnees_v3"))   # app-hackathon ou la copie


def test_filtres_customer_et_prospect_redonnent_tous_les_comptes(client):
    clients = client.get("/gor/v1/accounts", params={"account_type": "CUSTOMER"}).json()
    prospects = client.get("/gor/v1/accounts", params={"account_type": "PROSPECT"}).json()
    assert {c["account_type"] for c in clients} == {"CUSTOMER"}
    assert {c["account_type"] for c in prospects} == {"PROSPECT"}
    tous = client.get("/gor/v1/accounts").json()
    assert sorted(c["account_id"] for c in clients + prospects) == sorted(c["account_id"] for c in tous)
    assert sorted(c["account_id"] for c in tous) == sorted(c["account_id"] for c in lire("accounts"))
    assert set(tous[0]) == {"account_id", "account_name", "account_type", "account_situation", "industry", "country"}


def test_account_type_invalide_422(client):
    assert client.get("/gor/v1/accounts", params={"account_type": "DISTRIBUTOR"}).status_code == 422


def test_fiche_compte(client):
    corps = client.get("/gor/v1/accounts/ACC-002").json()
    assert corps["account_name"] == next(c["account_name"] for c in lire("accounts") if c["account_id"] == "ACC-002")
    assert [p["project_id"] for p in corps["projects"]] == [p["project_id"] for p in lire("projects")
                                                            if p["account_id"] == "ACC-002"]
    assert corps["opportunity_ids"] == sorted({l["opportunity_id"] for l in lire("opportunity_accounts")
                                               if l["account_id"] == "ACC-002"})


@pytest.mark.parametrize("identifiant", ["ACC-999", "ACC-001' OR 1=1", "acc-001"])
def test_compte_inconnu_404(client, identifiant):
    reponse = client.get(f"/gor/v1/accounts/{identifiant}")
    assert reponse.status_code == 404
    assert reponse.json()["detail"] == "compte inconnu"


def test_pistes_de_user_002_sont_celles_de_vitaspring(client):
    attendues = sorted({l["opportunity_id"] for l in lire("opportunity_accounts") if l["account_id"] == "ACC-002"})
    corps = client.get("/gor/v1/opportunities", params={"user_id": "USER-002"}).json()
    assert sorted(o["opportunity_id"] for o in corps) == attendues
    assert {"OPP-001", "OPP-002"} <= set(attendues)
    assert all(o["account_ids"] == ["ACC-002"] for o in corps)


def test_filtre_scenario(client):
    corps = client.get("/gor/v1/opportunities", params={"scenario_type": "SUCCESS_REPLICATION"}).json()
    assert [o["opportunity_id"] for o in corps] == [o["opportunity_id"] for o in lire("opportunities")
                                                    if o["scenario_type"] == "SUCCESS_REPLICATION"]


def test_opp_002_contient_la_preuve_peg_001(client):
    corps = client.get("/gor/v1/opportunities/OPP-002").json()
    preuve = next(e for e in corps["evidence"] if e["evidence_id"] == "DOC-PRJ-001")
    assert preuve["source_record_id"] == "PEG-001"
    assert {"evidence_role", "relevance_reason", "source_system", "source_object", "source_field",
            "excerpt_or_reference", "observed_at", "source_url"} <= set(preuve)
    assert [l["evidence_id"] for l in lire("opportunity_evidence") if l["opportunity_id"] == "OPP-002"] == \
        [e["evidence_id"] for e in corps["evidence"]]


def test_comptes_de_la_piste(client):
    corps = client.get("/gor/v1/opportunities/OPP-002/accounts").json()
    assert [(c["account_id"], c["match_reason"]) for c in corps] == \
        [(l["account_id"], l["match_reason"]) for l in lire("opportunity_accounts") if l["opportunity_id"] == "OPP-002"]
    assert corps[0]["account_name"]
    assert client.get("/gor/v1/opportunities/OPP-999/accounts").status_code == 404
    assert client.get("/gor/v1/opportunities/OPP-999").status_code == 404


def test_brief_reserve_au_commercial(client):
    assert client.get("/gor/v1/preparations/PREP-002", params={"user_id": "USER-002"}).json() == \
        next(b for b in lire("preparations") if b["preparation_id"] == "PREP-002")
    refus = client.get("/gor/v1/preparations/PREP-002", params={"user_id": "USER-004"})
    assert refus.status_code == 403
    assert refus.json() == {"detail": "brief réservé au commercial du compte"}
    assert client.get("/gor/v1/preparations/PREP-002").status_code == 422          # user_id obligatoire
    assert client.get("/gor/v1/preparations/PREP-999", params={"user_id": "USER-002"}).status_code == 404


def test_contacts(client):
    ok = client.get("/gor/v1/accounts/ACC-002/contacts", params={"user_id": "USER-002"})
    assert sorted(c["contact_id"] for c in ok.json()) == ["CON-003", "CON-004"]
    assert set(ok.json()[0]) == {"contact_id", "first_name", "last_name", "job_title", "role_in_project"}
    refus = client.get("/gor/v1/accounts/ACC-002/contacts", params={"user_id": "USER-004"})
    assert refus.status_code == 403
    assert "CON-" not in refus.text
    assert client.get("/gor/v1/accounts/ACC-004/contacts", params={"user_id": "USER-004"}).json() == []


@pytest.mark.parametrize("corps, code", [
    ({"user_id": "USER-002", "status": "CONVERTED"}, 422),
    ({"user_id": "USER-002", "status": "CONVERTED", "action_reference": "  "}, 422),
    ({"user_id": "USER-002", "status": "VIEWED"}, 422),
    ({"user_id": "USER-002", "status": "ON_HOLD", "comment": "x" * 501}, 422),
    ({"user_id": "USER-004", "status": "ON_HOLD"}, 403),
])
def test_decision_refusee(client, corps, code):
    assert client.post("/gor/v1/opportunities/OPP-002/decision", json=corps).status_code == code


def test_decision_convertie(client):
    reponse = client.post("/gor/v1/opportunities/OPP-002/decision",
                          json={"user_id": "USER-002", "status": "CONVERTED", "action_reference": "SF-OPP-0001"})
    assert reponse.status_code == 200
    corps = reponse.json()
    assert (corps["opportunity_id"], corps["status"], corps["action_reference"]) == ("OPP-002", "CONVERTED", "SF-OPP-0001")
    assert corps["enregistrement"] == "en mémoire, démo uniquement"
    assert "T" in corps["decided_at"]
    assert gor.DECISIONS[-1] == corps
    assert client.post("/gor/v1/opportunities/OPP-999/decision",
                       json={"user_id": "USER-002", "status": "ON_HOLD"}).status_code == 404


def test_dossier_introuvable_503(monkeypatch, tmp_path):
    monkeypatch.setenv("GOR_DATA_DIR", str(tmp_path))
    gor.reinitialiser()
    try:
        client = TestClient(api.app)
        reponse = client.get("/gor/v1/sante")
        assert reponse.status_code == 503
        assert "GOR_DATA_DIR" in reponse.json()["detail"]
        assert client.get("/sante").status_code == 200          # le reste de l'API marche
    finally:
        gor.reinitialiser()
