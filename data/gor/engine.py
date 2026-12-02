"""Deterministic, explainable GOR V3 demo logic.

The matching thresholds and vocabulary here are prototype rules, not approved
commercial policy. No real source connectors or authorization service are used.
"""

import json
import re
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path


DATASET_PATH = Path(__file__).with_name("reference_dataset.json")
PROJECT_STATUSES = {
    "INITIATED", "IN_PROGRESS", "BLOCKED", "SUSPENDED",
    "SUCCESSFUL", "FAILED", "CANCELLED", "CLOSED",
}
SIGNAL_WINDOWS_DAYS = {
    "PRODUCT_LAUNCH": 90,
    "COMPANY_STRATEGY": 180,
    "ACQUISITION": 180,
    "NEW_MARKET_ENTRY": 180,
    "REGULATORY_CHANGE": 365,
    "NEW_PRODUCT_CATEGORY": 120,
    "COMPANY_EXPANSION": 180,
    "OTHER": 90,
}
AGING_WINDOW_DAYS = 30
CENTRAL_MATCH_DIMENSIONS = {
    "industry", "product_category", "customer_need", "problem_or_blocker",
}
STOP_WORDS = {
    "a", "au", "aux", "avec", "de", "des", "du", "en", "et", "la", "le", "les",
    "un", "une", "pour", "sur", "dans", "sans", "par", "apres", "d", "l",
    "the", "of", "and", "to", "for", "in", "on", "with", "a", "an",
    "project", "projet", "projets", "client", "clientèle", "gamme", "produit",
    "produits", "nouveau", "nouvelle", "developper", "developpement",
}
TERM_GROUPS = (
    {"sucre", "sugar"},
    {"reduction", "reduire", "reduced", "reduce", "reduction"},
    {"gout", "gustatif", "gustative", "taste", "palatability", "appetence"},
    {"sensoriel", "sensorielle", "sensory", "sensor"},
    {"perte", "insuffisant", "insuffisante", "loss", "poor"},
    {"arome", "aromatique", "aromatic", "flavour", "flavor"},
    {"animal", "animale", "animaux", "pet"},
    {"boisson", "boissons", "drink", "drinks", "beverage", "beverages"},
    {"lessive", "laundry"},
)
RELATION_LABELS = {
    "SUCCESS_REPLICATION": "SUCCESSFUL_REFERENCE_FOR",
    "BLOCKED_RECOVERY": "POTENTIAL_RECOVERY_REFERENCE",
}
SCENARIO_ACTIONS = {
    "SUCCESS_REPLICATION": "Proposer une revue technique de l'approche utilisée sur le projet source.",
    "BLOCKED_PROJECT_RECOVERY": "Examiner avec les experts une piste de résolution issue du projet de référence.",
    "SUSPENDED_PROJECT_REACTIVATION": "Vérifier avec le client si le besoin du projet suspendu est redevenu prioritaire.",
    "PROSPECT_OPPORTUNITY": "Proposer un échange exploratoire sans présumer d'un besoin ou d'une intention d'achat.",
    "NEW_NEED_DETECTION": "Vérifier si le lancement annoncé crée un besoin que le prospect souhaite explorer.",
}


def load_dataset(path=DATASET_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _as_datetime(value):
    if not value:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _as_of(value):
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, date) and not isinstance(value, datetime):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def normalize(text):
    value = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _tokens(text):
    tokens = set(normalize(text).split()) - STOP_WORDS
    for group in TERM_GROUPS:
        if tokens & group:
            tokens -= group
            tokens.add(sorted(group)[0])
    return tokens


def _text_relation(source, target):
    if not source or not target:
        return "UNKNOWN"
    left = _tokens(source)
    right = _tokens(target)
    if not left or not right:
        return "UNKNOWN"
    overlap = left & right
    if overlap:
        return "MATCH"
    return "DIFFERENT"


def classify_project(project, as_of=None):
    """Keep business status separate from inactivity age."""
    status = project.get("project_status")
    valid = status in PROJECT_STATUSES
    if status == "SUCCESSFUL":
        valid = valid and bool(
            project.get("outcome_evidence_id")
            and project.get("outcome_evidence")
            and project.get("outcome_confirmed_at")
            and project.get("source_system")
            and project.get("source_record_id")
        )
    elif status == "BLOCKED":
        valid = valid and bool(
            project.get("blocker_category")
            and project.get("current_blocker")
            and project.get("last_activity_at")
        )
    elif status == "SUSPENDED":
        valid = valid and bool(project.get("current_blocker") and project.get("last_activity_at"))

    last_activity = _as_datetime(project.get("last_activity_at"))
    if last_activity is None:
        activity = "UNKNOWN"
    else:
        age_days = max(0, (_as_of(as_of) - last_activity).days)
        activity = "ACTIVE" if age_days < 90 else "INACTIVE" if age_days < 180 else "DORMANT"
    return {
        "project_id": project.get("project_id"),
        "project_status": status if status in PROJECT_STATUSES else "UNKNOWN",
        "activity_status": activity,
        "classification_valid": valid,
    }


def signal_freshness(signal, as_of=None):
    published = _as_datetime(signal.get("published_at"))
    if published is None:
        return {"freshness_status": "UNKNOWN", "age_days": None, "is_notifiable": False}
    elapsed_days = (_as_of(as_of) - published).days
    if elapsed_days < 0:
        return {"freshness_status": "UNKNOWN", "age_days": None, "is_notifiable": False}
    age_days = elapsed_days
    window = SIGNAL_WINDOWS_DAYS.get(signal.get("signal_type"))
    if window is None:
        return {"freshness_status": "UNKNOWN", "age_days": age_days, "is_notifiable": False}
    freshness = "FRESH" if age_days <= window - AGING_WINDOW_DAYS else (
        "AGING" if age_days <= window else "EXPIRED"
    )
    source_is_placeholder = ".invalid" in (signal.get("source_url") or "").lower()
    notifiable = (
        freshness == "FRESH"
        and signal.get("signal_status") == "VALIDATED"
        and bool(signal.get("validated_at"))
        and signal.get("source_reliability") in {"HIGH", "MEDIUM"}
        and bool(signal.get("source_url"))
        and not source_is_placeholder
    )
    return {
        "freshness_status": freshness,
        "age_days": age_days,
        "is_notifiable": notifiable,
    }


def deduplicate_signals(signals):
    seen = {}
    output = []
    for signal in signals:
        key = (
            signal.get("account_id"),
            signal.get("signal_type"),
            normalize(signal.get("source_url")),
            signal.get("published_at"),
            normalize(signal.get("signal_title")),
        )
        duplicate_of = seen.get(key)
        if duplicate_of is None:
            seen[key] = signal["signal_id"]
        output.append({
            "signal_id": signal["signal_id"],
            "is_duplicate": duplicate_of is not None,
            "duplicate_of": duplicate_of,
        })
    return output


def visible_contacts(dataset, account_id, authorized_contact_ids):
    """Filter demo contacts using IDs granted by the caller's real authorization layer."""
    allowed = set(authorized_contact_ids)
    return [
        contact for contact in dataset["contacts"]
        if contact["account_id"] == account_id
        and contact["contact_id"] in allowed
        and contact["is_active"]
    ]


def _categorical_relation(left, right):
    if not left or not right:
        return "UNKNOWN"
    return "MATCH" if normalize(left) == normalize(right) else "DIFFERENT"


def compare_projects(source, target):
    """Return unweighted, dimension-level similarities and explicit differences."""
    dimensions = {
        "industry": _categorical_relation(source.get("industry"), target.get("industry")),
        "product_category": _categorical_relation(source.get("product_category"), target.get("product_category")),
        "customer_need": _text_relation(source.get("customer_need"), target.get("customer_need")),
        "problem_or_blocker": _text_relation(
            source.get("initial_problem"),
            target.get("current_blocker") or target.get("initial_problem"),
        ),
        "expertise_or_solution": _text_relation(
            " ".join(filter(None, [source.get("solution_category"), source.get("developed_expertise")])),
            " ".join(filter(None, [target.get("solution_category"), target.get("developed_expertise")])),
        ),
        "context_constraints": _text_relation(
            source.get("technical_constraint"),
            target.get("technical_constraint"),
        ),
        "documented_source_outcome": (
            "MATCH" if classify_project(source)["classification_valid"]
            and source.get("project_status") == "SUCCESSFUL" else "UNKNOWN"
        ),
    }
    matches = [name for name in CENTRAL_MATCH_DIMENSIONS if dimensions[name] is True or dimensions[name] == "MATCH"]
    differences = [
        {"dimension": name, "source_value": source.get(source_key), "target_value": target.get(target_key)}
        for name, source_key, target_key in (
            ("industry", "industry", "industry"),
            ("product_category", "product_category", "product_category"),
            ("customer_need", "customer_need", "customer_need"),
            ("problem_or_blocker", "initial_problem", "current_blocker"),
        )
        if dimensions[name] == "DIFFERENT"
    ]
    level = "STRONG" if len(matches) >= 3 else "PARTIAL" if len(matches) >= 2 else "WEAK"
    return {
        "matching_dimensions": dimensions,
        "matched_central_dimensions": matches,
        "differences": differences,
        "match_level": level,
        "matching_score": None,
        "scoring_note": "Aucun score pondéré : les dimensions sont présentées séparément en attente de validation métier.",
    }


def _evidence(project):
    evidence_id = project.get("outcome_evidence_id")
    return {
        "evidence_id": evidence_id or "EVIDENCE-" + project["project_id"],
        "source_system": project["source_system"],
        "source_object": "ProjectOutcome" if evidence_id else "Project",
        "source_record_id": project["source_record_id"],
        "source_field": "outcome_evidence",
        "source_url": None,
        "excerpt_or_reference": project.get("outcome_evidence") or project.get("current_blocker"),
        "observed_at": project.get("outcome_confirmed_at") or project.get("last_activity_at"),
        "retrieved_at": project.get("last_updated_at"),
        "access_policy": "DEMO_ONLY_AUTHORIZATION_REQUIRED_IN_PRODUCTION",
        "freshness_status": "HISTORICAL_REFERENCE",
    }


def match_project_pair(source, target, accounts):
    if source.get("project_status") != "SUCCESSFUL":
        return None
    if not classify_project(source)["classification_valid"]:
        return None
    if target.get("project_status") not in {"BLOCKED", "SUSPENDED"}:
        return None
    if target["project_status"] == "BLOCKED" and not (
        target.get("blocker_category") and target.get("current_blocker")
    ):
        return None
    if target["project_status"] == "SUSPENDED" and not target.get("current_blocker"):
        return None

    comparison = compare_projects(source, target)
    if comparison["match_level"] == "WEAK":
        return None

    source_account = accounts[source["account_id"]]
    target_account = accounts[target["account_id"]]
    relation_type = (
        "SUCCESSFUL_REFERENCE_FOR" if target["project_status"] == "BLOCKED"
        else "POTENTIAL_RECOVERY_REFERENCE"
    )
    evidence = [_evidence(source), {
        "evidence_id": "EVIDENCE-" + target["project_id"],
        "source_system": target["source_system"],
        "source_object": "ProjectIssue",
        "source_record_id": target["source_record_id"],
        "source_field": "current_blocker",
        "source_url": None,
        "excerpt_or_reference": target.get("current_blocker"),
        "observed_at": target.get("last_activity_at"),
        "retrieved_at": target.get("last_updated_at"),
        "access_policy": "DEMO_ONLY_AUTHORIZATION_REQUIRED_IN_PRODUCTION",
        "freshness_status": "CURRENT",
    }]
    valid_source_evidence = bool(source.get("outcome_evidence_id") and source.get("outcome_evidence"))
    valid_target_evidence = bool(target.get("current_blocker") and target.get("blocker_category"))
    evidence_strength = "HIGH" if valid_source_evidence and valid_target_evidence else (
        "MEDIUM" if valid_source_evidence or valid_target_evidence else "LOW"
    )
    commercial_relevance = (
        "HIGH" if comparison["match_level"] == "STRONG" and target_account["relationship_status"] == "ACTIVE"
        else "MEDIUM" if comparison["match_level"] == "PARTIAL"
        else "LOW"
    )
    explanation = {
        "summary": (
            f"{source['project_id']} chez {source_account['account_name']} et "
            f"{target['project_id']} chez {target_account['account_name']} concordent sur "
            f"{', '.join(comparison['matched_central_dimensions'])}."
        ),
        "similarities": comparison["matched_central_dimensions"],
        "differences": comparison["differences"],
        "limits": [
            "La similarité identifie une piste, pas une preuve ni une garantie de transférabilité.",
            "Une validation technique et commerciale est requise avant toute réutilisation.",
        ],
    }
    return {
        "relation_id": f"REL-{source['project_id']}-{target['project_id']}",
        "source_project_id": source["project_id"],
        "target_project_id": target["project_id"],
        "source_account_id": source_account["account_id"],
        "target_account_id": target_account["account_id"],
        "relation_type": relation_type,
        **comparison,
        "commercial_relevance": commercial_relevance,
        "evidence_strength": evidence_strength,
        "evidence": evidence,
        "explanation": explanation,
        "created_at": "2026-12-02T00:00:00Z",
        "validation_status": "PENDING_TECHNICAL_VALIDATION",
    }


def build_recommendations(dataset, as_of=None):
    accounts = {a["account_id"]: a for a in dataset["accounts"]}
    projects = dataset["projects"]
    signals = dataset["signals"]
    duplicate_ids = {
        item["signal_id"] for item in deduplicate_signals(signals) if item["is_duplicate"]
    }
    relations = [
        pair
        for target in projects
        for source in projects
        if source["project_id"] != target["project_id"]
        for pair in [match_project_pair(source, target, accounts)]
        if pair
    ]
    recommendations = []
    for relation in relations:
        target = next(p for p in projects if p["project_id"] == relation["target_project_id"])
        target_account = accounts[target["account_id"]]
        scenario_types = (
            ["SUCCESS_REPLICATION", "BLOCKED_PROJECT_RECOVERY"]
            if target["project_status"] == "BLOCKED"
            else ["SUSPENDED_PROJECT_REACTIVATION"]
        )
        for scenario in scenario_types:
            recommendations.append({
                "opportunity_id": f"GOR-{scenario}-{relation['source_project_id']}-{relation['target_project_id']}",
                "scenario_type": scenario,
                "commercial_objective": {
                    "SUCCESS_REPLICATION": "REPLICATE_SUCCESS",
                    "BLOCKED_PROJECT_RECOVERY": "UNBLOCK_PROJECT",
                    "SUSPENDED_PROJECT_REACTIVATION": "REACTIVATE_ACCOUNT",
                }[scenario],
                "title": {
                    "SUCCESS_REPLICATION": "Réutiliser une expérience réussie",
                    "BLOCKED_PROJECT_RECOVERY": "Examiner une piste de déblocage",
                    "SUSPENDED_PROJECT_REACTIVATION": "Vérifier une possibilité de réactivation",
                }[scenario],
                "summary": relation["explanation"]["summary"],
                "target_account_id": target_account["account_id"],
                "target_account_name": target_account["account_name"],
                "source_project_id": relation["source_project_id"],
                "target_project_id": relation["target_project_id"],
                "project_relation": relation,
                "source_references": [item["evidence_id"] for item in relation["evidence"]],
                "recommended_next_action": SCENARIO_ACTIONS[scenario],
                "lifecycle_status": "NEW",
                "deduplication_key": f"{scenario}:{target_account['account_id']}:{relation['source_project_id']}:{relation['target_project_id']}",
                "created_at": "2026-12-02T00:00:00Z",
                "notification_eligible": relation["evidence_strength"] != "LOW",
            })

    for project in projects:
        if project["project_status"] != "SUSPENDED":
            continue
        account = accounts[project["account_id"]]
        for signal in signals:
            if signal["signal_id"] in duplicate_ids:
                continue
            if signal.get("account_id") != account["account_id"]:
                continue
            freshness = signal_freshness(signal, as_of)
            theme_match = _text_relation(
                project.get("product_category") or project.get("project_category"),
                signal.get("signal_description"),
            ) == "MATCH"
            if not theme_match:
                continue
            recommendations.append({
                "opportunity_id": f"GOR-SUSPENDED-{project['project_id']}-{signal['signal_id']}",
                "scenario_type": "SUSPENDED_PROJECT_REACTIVATION",
                "commercial_objective": "REACTIVATE_ACCOUNT",
                "title": "Vérifier une possibilité de réactivation",
                "summary": f"Un signal récent peut être rapproché du projet suspendu {project['project_id']}.",
                "target_account_id": account["account_id"],
                "target_account_name": account["account_name"],
                "source_project_id": None,
                "target_project_id": project["project_id"],
                "signal_ids": [signal["signal_id"]],
                "source_references": [signal["signal_id"], project["project_id"]],
                "recommended_next_action": SCENARIO_ACTIONS["SUSPENDED_PROJECT_REACTIVATION"],
                "lifecycle_status": "NEW",
                "deduplication_key": f"SUSPENDED_PROJECT_REACTIVATION:{account['account_id']}:{project['project_id']}",
                "created_at": "2026-12-02T00:00:00Z",
                "freshness": freshness,
                "notification_eligible": freshness["is_notifiable"],
                "watchouts": ["Le signal ne confirme pas que le besoin du projet est toujours d'actualité."],
            })

    for signal in signals:
        if signal["signal_id"] in duplicate_ids:
            continue
        account = accounts.get(signal.get("account_id"))
        if not account or account.get("account_type") != "PROSPECT":
            continue
        freshness = signal_freshness(signal, as_of)
        if freshness["freshness_status"] not in {"FRESH", "AGING"}:
            continue
        source_projects = [
            project for project in projects
            if project["project_status"] == "SUCCESSFUL"
            and accounts[project["account_id"]]["industry"] == account["industry"]
            and project.get("outcome_evidence_id")
        ]
        if not source_projects:
            continue
        source = source_projects[0]
        recommendations.append({
            "opportunity_id": f"GOR-PROSPECT-{account['account_id']}-{signal['signal_id']}",
            "scenario_type": "PROSPECT_OPPORTUNITY",
            "commercial_objective": "CONVERT_PROSPECT",
            "title": "Explorer un lancement public chez un prospect connu",
            "summary": (
                f"Un lancement public est associé à {account['account_name']}; "
                f"le projet {source['project_id']} documente une expertise dans le même secteur."
            ),
            "target_account_id": account["account_id"],
            "target_account_name": account["account_name"],
            "source_project_id": source["project_id"],
            "target_project_id": None,
            "signal_ids": [signal["signal_id"]],
            "source_references": [signal["signal_id"], source["outcome_evidence_id"]],
            "recommended_next_action": SCENARIO_ACTIONS["PROSPECT_OPPORTUNITY"],
            "lifecycle_status": "NEW",
            "deduplication_key": f"PROSPECT_OPPORTUNITY:{account['account_id']}:{signal['signal_type']}",
            "created_at": "2026-12-02T00:00:00Z",
            "freshness": freshness,
            "evidence_strength": "LOW" if not freshness["is_notifiable"] else "MEDIUM",
            "commercial_relevance": "MEDIUM",
            "notification_eligible": freshness["is_notifiable"],
            "watchouts": [
                "Un lancement public ne prouve ni un besoin fournisseur ni une intention d'achat.",
                "Le signal de ce jeu de démonstration utilise une URL fictive et ne peut pas déclencher une notification.",
                "Le projet de référence partage seulement un secteur; aucune adéquation produit n'est établie.",
            ],
        })

    return recommendations


def recommendation_brief(recommendation, dataset, generated_at="2026-12-02T00:00:00Z"):
    """Build a compact, evidence-linked brief without generative claims."""
    accounts = {a["account_id"]: a for a in dataset["accounts"]}
    projects = {p["project_id"]: p for p in dataset["projects"]}
    account = accounts[recommendation["target_account_id"]]
    project_relation = recommendation.get("project_relation")
    sources = list(recommendation.get("source_references", []))
    project_ids = [
        pid for pid in (recommendation.get("source_project_id"), recommendation.get("target_project_id")) if pid
    ]
    trigger = {
        "text": recommendation["summary"],
        "evidence_type": "fact" if project_relation else "hypothesis",
        "evidence_ids": sources,
        "source_references": (
            [
                {
                    "evidence_id": evidence["evidence_id"],
                    "source_system": evidence["source_system"],
                    "source_record_id": evidence["source_record_id"],
                    "observed_at": evidence["observed_at"],
                }
                for evidence in project_relation["evidence"]
            ]
            if project_relation else [
                {"signal_id": signal_id}
                for signal_id in recommendation.get("signal_ids", [])
            ]
        ),
    }
    reference = projects.get(recommendation.get("source_project_id"))
    relevance = {
        "text": (
            f"Le projet de référence {reference['project_id']} documente une expertise : "
            f"{reference['developed_expertise']}."
            if reference and reference.get("developed_expertise")
            else "Aucune référence technique suffisamment documentée n'est disponible."
        ),
        "evidence_type": "fact" if reference else "to_confirm",
        "evidence_ids": [reference["outcome_evidence_id"]] if reference and reference.get("outcome_evidence_id") else [],
        "watchout": "La similarité est une piste à valider, pas une garantie de transférabilité.",
    }
    client_context = {
        "text": f"{account['account_name']} — {account['industry']}, {account['country']}.",
        "evidence_type": "fact",
        "evidence_ids": [f"Account:{account['account_id']}"],
    }
    return {
        "account_id": account["account_id"],
        "opportunity_id": recommendation["opportunity_id"],
        "client_context": client_context,
        "trigger_and_date": trigger,
        "givaudan_relevance": relevance,
        "recommended_next_action": {
            "text": recommendation["recommended_next_action"],
            "evidence_type": "hypothesis",
            "evidence_ids": sources,
        },
        "supporting_resources": [
            {"project_id": pid, "evidence_ids": projects[pid].get("outcome_evidence_id") and
             [projects[pid]["outcome_evidence_id"]] or []}
            for pid in project_ids
        ],
        "watchouts": [
            "Les données sont fictives et les sources de démonstration ne sont pas des sources publiques vérifiables.",
            "Le commercial doit vérifier les informations et décider de l'action.",
            "La solution du projet de référence n'est pas garantie chez le compte cible.",
        ],
        "discovery_questions": [],
        "source_references": sources,
        "generated_at": generated_at,
        "version": "gor-v3-demo-rules-1",
        "generation_status": "RULES_ONLY",
    }
