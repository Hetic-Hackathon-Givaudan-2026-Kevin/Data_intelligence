"""Traçabilité GOR V3 (data/gor/tracabilite.py) : statuts, dormance, fraîcheur, preuves, droits.

Les comptes, projets, signaux et contacts ci-dessous reprennent le jeu fictif du document
« GOR — Réponses DATA » (DATA V3, 02/12/2026) ; ils n'existent que dans ces tests. Les preuves
(EV-…) et les URL en .test sont ajoutées ici pour tester la structure de preuve.

Lancer : pytest data/tests/test_gor_tracabilite.py
"""

import copy
import importlib.util
from datetime import date, timedelta
from pathlib import Path

import pytest

CHEMIN = Path(__file__).resolve().parents[1] / "gor" / "tracabilite.py"
_spec = importlib.util.spec_from_file_location("gor_tracabilite", CHEMIN)
gor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gor)

AUJOURD_HUI = date(2026, 12, 2)

COMPTES = [
    {"account_id": "ACC-001", "account_name": "FreshWave Beverages", "account_type": "CUSTOMER",
     "account_situation": "SUCCESSFUL_PROJECT_CUSTOMER", "relationship_status": "ACTIVE", "account_owner_id": "USER-001"},
    {"account_id": "ACC-002", "account_name": "VitaSpring Drinks", "account_type": "CUSTOMER",
     "account_situation": "BLOCKED_PROJECT_CUSTOMER", "relationship_status": "ACTIVE", "account_owner_id": "USER-002"},
    {"account_id": "ACC-003", "account_name": "Maison Éclat Parfums", "account_type": "PROSPECT",
     "account_situation": "KNOWN_PROSPECT", "relationship_status": "NEW", "account_owner_id": "USER-003",
     "known_need": "NULL — besoin non confirmé"},
    {"account_id": "ACC-004", "account_name": "PureHome Care", "account_type": "CUSTOMER",
     "account_situation": "DORMANT_CUSTOMER", "relationship_status": "INACTIVE", "account_owner_id": "USER-004"},
]
PROJETS = [
    {"project_id": "PRJ-001", "account_id": "ACC-001", "project_status": "SUCCESSFUL", "source_system": "Pegasus",
     "project_outcome": "Solution validée par le client et projet commercialisé",
     "outcome_evidence_id": "DOC-PRJ-001", "project_end_date": "2025-09-30", "last_activity_at": "2025-09-30"},
    {"project_id": "PRJ-002", "account_id": "ACC-002", "project_status": "BLOCKED", "source_system": "Pegasus",
     "current_blocker": "Profil gustatif jugé insuffisant lors des tests", "blocker_category": "SENSORY_PERFORMANCE",
     "project_end_date": None, "last_activity_at": "2026-11-15"},
    {"project_id": "PRJ-004", "account_id": "ACC-004", "project_status": "SUSPENDED", "source_system": "Pegasus",
     "current_blocker": "Priorité commerciale du client modifiée", "blocker_category": "CUSTOMER_PRIORITY",
     "last_activity_at": "2025-09-15"},
]
SIGNAUX = [
    {"signal_id": "SIG-003", "matched_account_id": "ACC-003", "signal_type": "PRODUCT_LAUNCH",
     "signal_title": "Annonce d'une nouvelle collection de parfums", "source_name": "Site officiel de l'entreprise",
     "source_url": "https://maison-eclat.test/collection", "published_at": "2026-11-20", "collected_at": "2026-11-21",
     "signal_status": "VALIDATED", "source_reliability": "HIGH"},
    {"signal_id": "SIG-004", "matched_account_id": "ACC-004", "signal_type": "PRODUCT_LAUNCH",
     "signal_title": "Annonce d'une nouvelle gamme de lessive", "source_name": "Site officiel de l'entreprise",
     "source_url": "https://purehome.test/lessive", "published_at": "2026-11-25", "collected_at": "2026-11-26",
     "signal_status": "VALIDATED", "source_reliability": "HIGH"},
]
PREUVES = {
    "EV-PRJ-002-BLOCAGE": {"evidence_id": "EV-PRJ-002-BLOCAGE", "account_id": "ACC-002", "source_system": "Pegasus",
                           "source_record_id": "PEG-002", "source_field": "current_blocker", "created_at": "2026-03-01",
                           "last_updated_at": "2026-11-15", "validation_status": "VALIDATED",
                           "source_reliability": "HIGH", "access_policy": "ACCOUNT_OWNER"},
    "DOC-PRJ-001": {"evidence_id": "DOC-PRJ-001", "account_id": "ACC-001", "source_system": "Pegasus",
                    "source_record_id": "PEG-001", "document_ref": "Validation client et passage en production",
                    "created_at": "2025-09-30", "last_updated_at": "2025-10-05", "validation_status": "VALIDATED",
                    "source_reliability": "HIGH", "access_policy": "INTERNAL_REFERENCE", "reference_validated": True},
}
CONTACTS = [
    {"contact_id": "CON-001", "account_id": "ACC-001", "role_in_project": "TECHNICAL_CONTACT", "is_active": True, "is_authorized_for_user": True},
    {"contact_id": "CON-003", "account_id": "ACC-002", "role_in_project": "PROJECT_MANAGER", "is_active": True, "is_authorized_for_user": True},
    {"contact_id": "CON-004", "account_id": "ACC-002", "role_in_project": "TECHNICAL_CONTACT", "is_active": True, "is_authorized_for_user": True},
    {"contact_id": "CON-006", "account_id": "ACC-004", "role_in_project": "PROJECT_MANAGER", "is_active": False, "is_authorized_for_user": True},
]
PAR_ID = {c["account_id"]: c for c in COMPTES}
RELATION = {"relation_id": "REL-001", "source_project_id": "PRJ-001", "target_project_id": "PRJ-002",
            "relation_type": "POTENTIAL_RECOVERY_REFERENCE",
            "matching_dimensions": ["industry", "product_category", "customer_need", "initial_problem",
                                    "developed_expertise", "project_outcome"],
            "commercial_relevance": "HIGH", "evidence_strength": "MEDIUM",
            "explanation": "Même besoin de réduction du sucre et même perte de goût ; PRJ-001 a été validé."}
RECO_P02 = {
    "opportunity_id": "GOR-OP-P02", "scenario_type": "BLOCKED_PROJECT_RECOVERY",
    "commercial_relevance": "HIGH", "evidence_strength": "MEDIUM",
    "statements": [
        {"texte": "Le projet de VitaSpring est bloqué sur le profil gustatif.", "nature": "FAIT",
         "evidence_ids": ["EV-PRJ-002-BLOCAGE"]},
        {"texte": "Un projet comparable de réduction du sucre a été validé chez FreshWave.", "nature": "RAPPROCHEMENT",
         "evidence_ids": ["DOC-PRJ-001"]},
        {"texte": "L'expertise utilisée pourrait être une piste à examiner avec les équipes techniques.",
         "nature": "HYPOTHESE", "evidence_ids": []},
    ],
    "limitations": ["La transférabilité doit être validée techniquement."],
}


def jours_avant(n):
    return (AUJOURD_HUI - timedelta(days=n)).isoformat()


# --- Valeurs fermées ---

def test_valeurs_fermees_conformes_au_document():
    assert len(gor.SCENARIO_TYPE) == 5 and len(gor.ACCOUNT_SITUATION) == 5
    assert "STRATEGIC_CUSTOMER" not in gor.ACCOUNT_SITUATION
    assert set(gor.PROJECT_STATUS) == {"INITIATED", "IN_PROGRESS", "BLOCKED", "SUSPENDED", "SUCCESSFUL",
                                       "FAILED", "CANCELLED", "CLOSED"}
    assert len(gor.BLOCKER_CATEGORY) == 9 and len(gor.ROLE_IN_PROJECT) == 8 and len(gor.RELATION_TYPE) == 6
    assert gor.FENETRE_SIGNAL_JOURS["PRODUCT_LAUNCH"] == 90
    assert gor.FENETRE_SIGNAL_JOURS["REGULATORY_CHANGE"] == 365
    assert gor.FENETRE_SIGNAL_JOURS["NEW_PRODUCT_CATEGORY"] == 120


# --- Statuts et dormance ---

@pytest.mark.parametrize("jours, attendu", [(0, "ACTIVE"), (89, "ACTIVE"), (90, "INACTIVE"),
                                            (179, "INACTIVE"), (180, "DORMANT"), (443, "DORMANT")])
def test_seuils_de_dormance(jours, attendu):
    assert gor.activity_status(jours_avant(jours), AUJOURD_HUI) == attendu


def test_activite_sans_date():
    assert gor.activity_status(None, AUJOURD_HUI) is None


def test_projets_du_document_conformes():
    for projet in PROJETS:
        assert gor.verifier_projet(projet) == []
    assert gor.activity_status("2026-11-15", AUJOURD_HUI) == "ACTIVE"     # PRJ-002
    assert gor.activity_status("2025-09-15", AUJOURD_HUI) == "DORMANT"    # PRJ-004 reste SUSPENDED


def test_bloque_ancien_reste_bloque_mais_devient_dormant():
    projet = dict(PROJETS[1], last_activity_at=jours_avant(200))
    assert gor.verifier_projet(projet) == [] and projet["project_status"] == "BLOCKED"
    assert gor.activity_status(projet["last_activity_at"], AUJOURD_HUI) == "DORMANT"


def test_reussi_sans_preuve_refuse():
    projet = {k: v for k, v in PROJETS[0].items() if k != "outcome_evidence_id"}
    assert any("preuve" in p for p in gor.verifier_projet(projet))
    assert not gor.est_reference_reussie(projet)
    assert gor.est_reference_reussie(PROJETS[0])


def test_cloture_n_est_jamais_une_reussite():
    projet = dict(PROJETS[0], project_status="CLOSED")
    assert gor.verifier_projet(projet) == [] and not gor.est_reference_reussie(projet)


def test_dormant_n_est_pas_un_statut():
    assert gor.verifier_projet(dict(PROJETS[1], project_status="DORMANT"))


@pytest.mark.parametrize("categorie", [None, "GOUT"])
def test_bloque_sans_categorie_valide(categorie):
    assert any("catégorie" in p for p in gor.verifier_projet(dict(PROJETS[1], blocker_category=categorie)))


def test_suspendu_sans_motif():
    projet = {k: v for k, v in PROJETS[2].items() if k != "current_blocker"}
    assert any("motif" in p for p in gor.verifier_projet(projet))


def test_comptes_du_document_conformes():
    for compte in COMPTES:
        assert gor.verifier_compte(compte, PROJETS) == []


def test_client_strategique_supprime():
    assert gor.verifier_compte(dict(COMPTES[0], account_situation="STRATEGIC_CUSTOMER"), PROJETS)


def test_prospect_sans_besoin_invente():
    assert any("besoin" in p for p in gor.verifier_compte(dict(COMPTES[2], known_need="Réduire le sucre"), PROJETS))


def test_situation_bloquee_sans_projet_bloque():
    projets = [dict(PROJETS[1], project_status="IN_PROGRESS")]
    assert gor.verifier_compte(COMPTES[1], projets)


# --- Fraîcheur et déduplication ---

def test_signaux_du_document_frais_et_notifiables():
    for signal in SIGNAUX:
        assert gor.verifier_signal(signal) == []
        assert gor.freshness_status(signal, AUJOURD_HUI) == "FRESH"
        assert gor.est_notifiable(signal, AUJOURD_HUI)


def test_age_mesure_a_la_publication_pas_a_la_collecte():
    # Exemple du document : publié le 10 janvier, collecté le 20 novembre.
    article = dict(SIGNAUX[0], signal_id="SIG-X", published_at="2026-01-10", collected_at="2026-11-20")
    assert gor.freshness_status(article, AUJOURD_HUI) == "EXPIRED"
    assert not gor.est_notifiable(article, AUJOURD_HUI)


@pytest.mark.parametrize("type_signal, jours, attendu", [
    ("PRODUCT_LAUNCH", 60, "FRESH"), ("PRODUCT_LAUNCH", 80, "AGING"), ("PRODUCT_LAUNCH", 91, "EXPIRED"),
    ("REGULATORY_CHANGE", 300, "AGING"), ("REGULATORY_CHANGE", 366, "EXPIRED"), ("INCONNU", 80, "AGING"),
])
def test_fenetres_par_type(type_signal, jours, attendu):
    signal = dict(SIGNAUX[0], signal_type=type_signal, published_at=jours_avant(jours))
    assert gor.freshness_status(signal, AUJOURD_HUI) == attendu


def test_sans_date_de_publication():
    assert gor.freshness_status(dict(SIGNAUX[0], published_at=None), AUJOURD_HUI) == "UNKNOWN"


def test_signal_sans_url_ou_non_valide_pas_notifiable():
    assert any("source_url" in p for p in gor.verifier_signal(dict(SIGNAUX[1], source_url=None)))
    assert not gor.est_notifiable(dict(SIGNAUX[1], source_url=None), AUJOURD_HUI)
    assert not gor.est_notifiable(dict(SIGNAUX[1], signal_status="PENDING"), AUJOURD_HUI)


def test_nouvelle_collecte_d_un_meme_article_dedupliquee():
    recollecte = dict(SIGNAUX[0], signal_id="SIG-003-BIS", collected_at="2026-11-30")
    gardes, doublons = gor.dedupliquer([recollecte, SIGNAUX[0], SIGNAUX[1]])
    assert len(gardes) == 2 and doublons == ["SIG-003-BIS"]
    assert {s["signal_id"] for s in gardes} == {"SIG-003", "SIG-004"}


def test_pas_de_double_notification():
    journal = gor.JournalNotifications()
    journal.noter("USER-003", SIGNAUX[0])
    assert journal.deja_notifie("USER-003", dict(SIGNAUX[0], signal_id="SIG-003-BIS", collected_at="2026-11-30"))
    assert not journal.deja_notifie("USER-001", SIGNAUX[0])
    assert not journal.deja_notifie("USER-003", dict(SIGNAUX[0], signal_title="Nouvelle gamme d'eaux de toilette"))


# --- Preuves, droits et recommandations ---

def test_preuves_valides():
    for preuve in PREUVES.values():
        assert gor.verifier_preuve(preuve) == []


def test_preuve_sans_origine_refusee():
    preuve = {k: v for k, v in PREUVES["EV-PRJ-002-BLOCAGE"].items() if k not in ("source_field", "source_record_id")}
    problemes = gor.verifier_preuve(preuve)
    assert any("source_record_id" in p for p in problemes) and any("origine" in p for p in problemes)


def test_droits_sur_les_preuves():
    blocage = PREUVES["EV-PRJ-002-BLOCAGE"]
    assert gor.preuve_visible(blocage, "USER-002", PAR_ID)
    assert not gor.preuve_visible(blocage, "USER-001", PAR_ID)
    reference = PREUVES["DOC-PRJ-001"]
    assert gor.preuve_visible(reference, "USER-002", PAR_ID)
    assert not gor.preuve_visible(dict(reference, reference_validated=False), "USER-002", PAR_ID)
    assert not gor.preuve_visible(dict(blocage, access_policy="INCONNUE"), "USER-002", PAR_ID)


def test_force_des_preuves():
    assert gor.force_des_preuves(list(PREUVES.values())) == "HIGH"
    assert gor.force_des_preuves([PREUVES["DOC-PRJ-001"]]) == "MEDIUM"
    assert gor.force_des_preuves([dict(PREUVES["DOC-PRJ-001"], validation_status="PENDING")]) == "LOW"


def test_recommandation_p02_conforme():
    assert gor.verifier_recommandation(RECO_P02, PREUVES, "USER-002", PAR_ID) == []


def test_fait_sans_preuve_refuse():
    reco = copy.deepcopy(RECO_P02)
    reco["statements"][0]["evidence_ids"] = []
    assert any("sans preuve" in p for p in gor.verifier_recommandation(reco, PREUVES, "USER-002", PAR_ID))


def test_solution_presentee_comme_garantie_refusee():
    reco = copy.deepcopy(RECO_P02)
    reco["statements"][2]["texte"] = "La solution de FreshWave fonctionnera chez VitaSpring."
    assert any("garantie" in p for p in gor.verifier_recommandation(reco, PREUVES, "USER-002", PAR_ID))


def test_recommandation_sans_limite_refusee():
    reco = dict(RECO_P02, limitations=[])
    assert any("limite" in p for p in gor.verifier_recommandation(reco, PREUVES, "USER-002", PAR_ID))


def test_preuve_non_autorisee_dans_une_recommandation():
    problemes = gor.verifier_recommandation(RECO_P02, PREUVES, "USER-001", PAR_ID)
    assert any("non autorisée" in p for p in problemes)


def test_axes_separes_obligatoires():
    reco = {k: v for k, v in RECO_P02.items() if k != "evidence_strength"}
    assert any("evidence_strength" in p for p in gor.verifier_recommandation(reco, PREUVES, "USER-002", PAR_ID))


def test_relation_p0_tracable():
    assert gor.verifier_relation(RELATION) == []


@pytest.mark.parametrize("dimensions", [["industry"], ["industry", "customer_need"]])
def test_relation_sur_le_seul_secteur_refusee(dimensions):
    assert gor.verifier_relation(dict(RELATION, matching_dimensions=dimensions))


def test_contacts_visibles():
    visibles = {c["contact_id"] for c in gor.contacts_visibles(CONTACTS, "USER-002", PAR_ID)}
    assert visibles == {"CON-003", "CON-004"}
    assert gor.contacts_visibles(CONTACTS, "USER-004", PAR_ID) == []   # CON-006 inactif


def test_controle_d_un_jeu_complet():
    jeu = {"accounts": COMPTES, "projects": PROJETS, "signals": SIGNAUX, "evidence": list(PREUVES.values()),
           "relations": [RELATION], "contacts": CONTACTS}
    rapport = gor.controler_jeu(jeu, AUJOURD_HUI)
    assert all(rapport[k] == [] for k in ("comptes", "projets", "signaux", "preuves", "relations", "contacts"))
    assert rapport["activite"] == {"PRJ-001": "DORMANT", "PRJ-002": "ACTIVE", "PRJ-004": "DORMANT"}
    assert rapport["fraicheur"] == {"SIG-003": "FRESH", "SIG-004": "FRESH"}
