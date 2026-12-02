import csv
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

DATA = Path(__file__).resolve().parents[1]
GOR = DATA / "gor"
_engine_spec = importlib.util.spec_from_file_location("gor_v3_engine", GOR / "engine.py")
engine = importlib.util.module_from_spec(_engine_spec)
_engine_spec.loader.exec_module(engine)
dataset = engine.load_dataset()
AS_OF = datetime(2026, 12, 2, tzinfo=timezone.utc)

_api_spec = importlib.util.spec_from_file_location("api_main_gor_v3", DATA / "api" / "main.py")
api = importlib.util.module_from_spec(_api_spec)
_api_spec.loader.exec_module(api)


def test_reference_dataset_relations_and_fictional_scopes():
    assert len(dataset["accounts"]) == 10
    assert len(dataset["contacts"]) == 10
    assert {p["project_id"] for p in dataset["projects"]} == {
        "PRJ-001", "PRJ-002", "PRJ-004", "PRJ-006", "PRJ-007", "PRJ-008",
    }
    accounts = {a["account_id"] for a in dataset["accounts"]}
    assert all(c["account_id"] in accounts for c in dataset["contacts"])
    assert all(".invalid" in s["source_url"] for s in dataset["signals"])


def test_client_list_and_prospect_cards_match_reference_dataset():
    with open(GOR / "liste_clients.csv", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter=";"))
    expected_customers = {
        account["account_id"] for account in dataset["accounts"]
        if account["account_type"] == "CUSTOMER"
    }
    assert {row["account_id"] for row in rows} == expected_customers

    cards = (GOR / "fiches_prospects.md").read_text(encoding="utf-8")
    prospects = [account for account in dataset["accounts"] if account["account_type"] == "PROSPECT"]
    assert len(prospects) == 3
    for prospect in prospects:
        assert f"## {prospect['account_id']} — {prospect['account_name']}" in cards
        assert prospect["known_need"] is None
    assert cards.count("**Non confirmé** (`known_need = null`)") == len(prospects)
    assert "example.invalid" in cards


def test_p0_relation_is_explainable_unweighted_and_evidenced():
    recommendations = engine.build_recommendations(dataset, AS_OF)
    p01 = next(r for r in recommendations if r["scenario_type"] == "SUCCESS_REPLICATION")
    p02 = next(r for r in recommendations if r["scenario_type"] == "BLOCKED_PROJECT_RECOVERY")
    for item in (p01, p02):
        relation = item["project_relation"]
        assert relation["source_project_id"] == "PRJ-001"
        assert relation["target_project_id"] == "PRJ-002"
        assert relation["match_level"] == "STRONG"
        assert relation["matching_score"] is None
        assert len(relation["matched_central_dimensions"]) >= 3
        assert relation["evidence_strength"] == "HIGH"
        assert relation["commercial_relevance"] == "HIGH"
        assert relation["validation_status"] == "PENDING_TECHNICAL_VALIDATION"
        assert relation["explanation"]["differences"] == []
        assert all(e["source_record_id"] and e["source_system"] for e in relation["evidence"])
    assert p01["commercial_objective"] != p02["commercial_objective"]
    assert "garantie" in " ".join(p02["project_relation"]["explanation"]["limits"]).lower()


def test_project_business_status_does_not_follow_activity_age():
    successful = next(p for p in dataset["projects"] if p["project_id"] == "PRJ-001")
    blocked = next(p for p in dataset["projects"] if p["project_id"] == "PRJ-002")
    suspended = next(p for p in dataset["projects"] if p["project_id"] == "PRJ-004")
    assert engine.classify_project(successful, AS_OF) == {
        "project_id": "PRJ-001", "project_status": "SUCCESSFUL",
        "activity_status": "DORMANT", "classification_valid": True,
    }
    assert engine.classify_project(blocked, AS_OF)["project_status"] == "BLOCKED"
    assert engine.classify_project(blocked, AS_OF)["activity_status"] == "ACTIVE"
    assert engine.classify_project(suspended, AS_OF)["project_status"] == "SUSPENDED"


def test_success_without_documented_outcome_is_not_a_reference():
    project = dict(next(p for p in dataset["projects"] if p["project_id"] == "PRJ-001"))
    project["outcome_evidence_id"] = None
    assert engine.classify_project(project, AS_OF)["classification_valid"] is False
    target = next(p for p in dataset["projects"] if p["project_id"] == "PRJ-002")
    accounts = {a["account_id"]: a for a in dataset["accounts"]}
    assert engine.match_project_pair(project, target, accounts) is None


def test_blocked_project_requires_documented_blocker():
    project = dict(next(p for p in dataset["projects"] if p["project_id"] == "PRJ-002"))
    project["current_blocker"] = None
    source = next(p for p in dataset["projects"] if p["project_id"] == "PRJ-001")
    accounts = {a["account_id"]: a for a in dataset["accounts"]}
    assert engine.match_project_pair(source, project, accounts) is None


def test_signal_age_uses_publication_date_and_placeholder_is_not_notifiable():
    signal = next(s for s in dataset["signals"] if s["signal_id"] == "SIG-003")
    result = engine.signal_freshness(signal, AS_OF)
    assert result == {"freshness_status": "FRESH", "age_days": 12, "is_notifiable": False}
    old = dict(signal, published_at="2026-07-01T00:00:00Z", collected_at="2026-12-01T00:00:00Z")
    assert engine.signal_freshness(old, AS_OF)["freshness_status"] == "EXPIRED"
    undated = dict(signal, published_at=None)
    assert engine.signal_freshness(undated, AS_OF)["freshness_status"] == "UNKNOWN"
    future = dict(signal, published_at="2026-12-03T00:00:00Z")
    assert engine.signal_freshness(future, AS_OF) == {
        "freshness_status": "UNKNOWN", "age_days": None, "is_notifiable": False,
    }


def test_signal_requires_timestamped_validation_and_reliable_real_source():
    signal = dict(
        next(s for s in dataset["signals"] if s["signal_id"] == "SIG-003"),
        source_url="https://news.example.com/article",
        validated_at="2026-11-22T00:00:00Z",
    )
    assert engine.signal_freshness(signal, AS_OF)["is_notifiable"] is True
    assert engine.signal_freshness(dict(signal, validated_at=None), AS_OF)["is_notifiable"] is False
    assert engine.signal_freshness(dict(signal, source_reliability="LOW"), AS_OF)["is_notifiable"] is False


def test_duplicate_signals_return_canonical_original_id():
    signal = next(s for s in dataset["signals"] if s["signal_id"] == "SIG-003")
    duplicate = dict(signal, signal_id="SIG-DUP")
    result = engine.deduplicate_signals([signal, duplicate])
    assert result[0]["is_duplicate"] is False
    assert result[1] == {"signal_id": "SIG-DUP", "is_duplicate": True, "duplicate_of": "SIG-003"}
    other_account = dict(signal, signal_id="SIG-OTHER", account_id="ACC-004")
    assert all(not item["is_duplicate"] for item in engine.deduplicate_signals([signal, other_account]))


def test_contact_visibility_uses_caller_authorization_not_fixture_flag():
    contacts = engine.visible_contacts(dataset, "ACC-001", {"CON-001", "CON-006"})
    assert [contact["contact_id"] for contact in contacts] == ["CON-001"]


def test_missing_categorical_dimensions_are_unknown_not_differences():
    source = {"industry": "Beverages", "product_category": "Functional drinks"}
    target = {"industry": None, "product_category": "Other"}
    comparison = engine.compare_projects(source, target)
    assert comparison["matching_dimensions"]["industry"] == "UNKNOWN"
    assert comparison["matching_dimensions"]["product_category"] == "DIFFERENT"
    assert {item["dimension"] for item in comparison["differences"]} == {"product_category"}


def test_brief_has_required_blocks_and_evidence_references():
    recommendations = engine.build_recommendations(dataset, AS_OF)
    p01 = next(r for r in recommendations if r["scenario_type"] == "SUCCESS_REPLICATION")
    brief = engine.recommendation_brief(p01, dataset)
    assert brief["account_id"] == "ACC-002"
    assert brief["opportunity_id"] == p01["opportunity_id"]
    for field in ("client_context", "trigger_and_date", "givaudan_relevance", "recommended_next_action"):
        assert brief[field]["text"]
        assert brief[field]["evidence_type"] in {"fact", "hypothesis", "to_confirm"}
    assert brief["source_references"]
    assert brief["generation_status"] == "RULES_ONLY"
    assert brief["discovery_questions"] == []


@pytest.fixture(scope="module")
def client():
    return TestClient(api.app)


def test_api_serves_p0_recommendation_and_brief(client):
    recommendations = client.get("/v3/gor/recommendations").json()
    p01 = next(r for r in recommendations if r["scenario_type"] == "SUCCESS_REPLICATION")
    assert client.get(f"/v3/gor/recommendations/{p01['opportunity_id']}").status_code == 200
    response = client.get(
        f"/v3/gor/recommendations/{p01['opportunity_id']}/brief",
        params={"account_id": "ACC-002"},
    )
    assert response.status_code == 200
    assert response.json()["source_references"]
    assert "contacts" not in response.json()


@pytest.mark.parametrize(
    "url,params,status",
    [
        ("/v3/gor/recommendations/GOR-unknown", None, 404),
        ("/v3/gor/recommendations/GOR-unknown/brief", {"account_id": "ACC-002"}, 404),
        ("/v3/gor/recommendations/GOR-SUCCESS_REPLICATION-PRJ-001-PRJ-002/brief",
         {"account_id": "ACC-001"}, 422),
    ],
)
def test_api_rejects_unknown_or_mismatched_selection(client, url, params, status):
    assert client.get(url, params=params).status_code == status
