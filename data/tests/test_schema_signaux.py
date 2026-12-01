"""Schéma commun des signaux (data/schema) et table thèmes ↔ secteurs (data/referentiels).

Lancer : pytest data/tests/test_schema_signaux.py
"""

import importlib.util
import json
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]


def charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, RACINE / chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


norm = charger("normaliser_signaux", "data/schema/normaliser_signaux.py")
themes = charger("themes", "data/referentiels/themes.py")
SIGNAUX = norm.construire()
CLIENTS = {c["id"]: c for c in norm.lire(norm.CLIENTS_V1)}


# --- Schéma commun ---------------------------------------------------------------------------

def test_tous_les_signaux_sont_repris():
    attendus = sum(len(norm.lire(f)) for f in norm.SOURCES.values())
    assert len(SIGNAUX) == attendus == 29


def test_chaque_signal_respecte_le_schema():
    for s in SIGNAUX:
        assert norm.erreurs_schema(s) == [], s["id"]


def test_schema_json_officiel_si_disponible():
    jsonschema = pytest.importorskip("jsonschema")
    for s in SIGNAUX:
        jsonschema.validate(s, norm.SCHEMA)


def test_le_controle_detecte_un_signal_faux():
    faux = dict(SIGNAUX[0], confidence="tres haute", source_date="05/11/2026")
    del faux["description"]
    erreurs = norm.erreurs_schema(faux)
    assert any("description" in e for e in erreurs)
    assert any("confidence" in e for e in erreurs)
    assert any("source_date" in e for e in erreurs)


def test_toutes_les_valeurs_d_origine_ont_un_code_commun():
    for origine, fichier in norm.SOURCES.items():
        for s in norm.lire(fichier):
            for champ in ("source_type", "confidence", "evidence_type"):
                assert s[champ] in norm.table_inverse(champ, origine), (origine, s["id"], champ)


def test_valeur_inconnue_refusee():
    with pytest.raises(ValueError, match="absent de vocabulaire"):
        norm.traduire("source_type", "tweet", "api_v1", "sig-x")


def test_chaque_code_commun_a_un_libelle_francais():
    for champ in ("source_type", "confidence", "evidence_type"):
        for code, info in norm.VOCABULAIRE[champ].items():
            assert info["libelle"].strip(), (champ, code)


def test_libelles_identiques_a_ceux_de_l_api():
    """Le libellé affiché par ia/main.py (SOURCES) reste le même pour les 5 types de l'API V1."""
    affiches = {"compte_rendu": "compte rendu", "demande_client": "demande du client",
                "historique": "historique commercial", "projet": "suivi de projet", "veille_marche": "veille marché"}
    for valeur, libelle in affiches.items():
        code = norm.table_inverse("source_type", "api_v1")[valeur]
        assert norm.VOCABULAIRE["source_type"][code]["libelle"] == libelle


def test_clients_rattaches_existent():
    for s in SIGNAUX:
        assert s["client_id"] is None or s["client_id"] in CLIENTS, s["id"]


def test_les_3_clients_demo_v2_sont_les_clients_1_a_3():
    v2 = {c["id"]: c for c in norm.lire(RACINE / "data" / "demo_v2" / "clients.json")}
    for id_v2, id_v1 in norm.VOCABULAIRE["client_id_demo_v2"].items():
        if id_v2 == "description":
            continue
        assert v2[id_v2]["name"] == CLIENTS[id_v1]["name"], id_v2


def test_signaux_api_v1_ont_tous_un_client():
    """Dans l'API V1, chaque signal passe par une opportunité, donc par un client."""
    assert all(s["client_id"] for s in SIGNAUX if s["origine"] == "api_v1")


def test_fichier_unifie_a_jour():
    assert (norm.SORTIE).read_text(encoding="utf-8").replace("\r\n", "\n") == norm.texte(SIGNAUX), \
        "relancer python data/schema/normaliser_signaux.py"


# --- Table thèmes ↔ secteurs -----------------------------------------------------------------

def test_chaque_secteur_client_a_au_moins_un_theme():
    couverts = {s for t in themes.THEMES.values() for s in t["secteurs"]}
    orphelins = sorted({c["sector"] for c in CLIENTS.values()} - couverts)
    assert not orphelins, f"Secteurs sans thème : {orphelins}"


def test_secteurs_de_la_table_existent():
    connus = {c["sector"] for c in CLIENTS.values()}
    for code, t in themes.THEMES.items():
        assert set(t["secteurs"]) <= connus, (code, set(t["secteurs"]) - connus)


def test_chaque_theme_mene_a_un_client():
    for code in themes.THEMES:
        assert themes.clients_du_theme(code), code


def test_chaque_signal_de_marche_a_un_theme():
    rattaches = {s for t in themes.THEMES.values() for s in t["signaux"]}
    sans_client = {s["id"] for s in SIGNAUX if s["client_id"] is None}
    assert sans_client <= rattaches, f"Signaux de marché sans thème : {sorted(sans_client - rattaches)}"
    assert rattaches <= {s["id"] for s in SIGNAUX}, "id de signal inconnu dans themes_secteurs.json"


def test_chaque_signal_de_marche_est_reconnu_par_ses_mots_cles():
    """Le thème rattaché à la main est aussi retrouvé automatiquement dans la description."""
    par_id = {s["id"]: s for s in SIGNAUX}
    for code, t in themes.THEMES.items():
        for id_signal in t["signaux"]:
            assert code in themes.themes_du_texte(par_id[id_signal]["description"]), (code, id_signal)


@pytest.mark.parametrize("texte,theme", [
    ("Les BOISSONS ÉNERGISANTES progressent", "boissons_fonctionnelles"),
    ("Plant-based dairy is growing in Sweden", "alternatives_vegetales"),
    ("Nouvelle gamme zéro sucre", "reduction_sucre"),
    ("Fragrance launches in skincare", "parfums_cosmetique"),
])
def test_reconnaissance_francais_anglais_accents(texte, theme):
    assert theme in themes.themes_du_texte(texte)


def test_texte_hors_sujet_sans_theme():
    assert themes.themes_du_texte("Résultats du championnat de football") == []
