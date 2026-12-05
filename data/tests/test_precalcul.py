"""Traçabilité des réponses pré-générées (data/precalcul, docs/TRACABILITE.md section 4).

Lancer : pytest data/tests/test_precalcul.py
Les tests n'ont besoin ni d'Ollama ni de l'API RAG : une fausse API tourne pendant le test.
Les réponses ci-dessous sont des exemples de test, pas des résultats du modèle.
"""

import copy
import json
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "precalcul"))
import precalculer  # noqa: E402
import verifier_cache as vc  # noqa: E402

EXTRAITS = [{"section": "À confirmer", "texte": "Budget non confirmé.", "score": 0.71},
            {"section": "Projets", "texte": "Projet boisson en cours.", "score": 0.64}]


def question(texte, origine="modele", justif=None):
    return {"question": texte, "objectif": "Savoir si le projet a un budget.",
            "information_recherchee": "Budget", "origine": origine, "justifiee_par": justif}


def reponse(**modifs):
    r = {"id": "RP-4-1", "route": "/questions-client", "demande": {"client": "PepsiCo"}, "client_id": "4",
         "client": "PepsiCo", "questions": [question("Q1 ?"), question("Q2 ?"), question("Q3 ?")],
         "source": "modele", "model": "qwen2.5:1.5b", "duree_s": 41.2, "extraits": copy.deepcopy(EXTRAITS),
         "modele_embeddings": "nomic-embed-text", "genere_le": "2026-12-01T10:02:31+01:00",
         "statut": "a_verifier", "verifie_par": None, "verifie_le": None, "commentaire": None}
    r.update(modifs)
    return r


def validee(**modifs):
    qs = [question("Q1 ?", justif="À confirmer"), question("Q2 ?", justif="Projets"), question("Q3 ?", justif="À confirmer")]
    return reponse(**{"questions": qs, "statut": "validee", "verifie_par": "Data",
                      "verifie_le": "2026-12-01T11:00:00+01:00", **modifs})


def fichier(*reponses):
    return {"format": vc.FORMAT, "reponses": list(reponses)}


def regles(erreurs):
    return {re.search(r"\bR\d\b", e).group() for e in erreurs}


def test_reponse_complete_acceptee():
    assert vc.verifier(fichier(reponse(), validee(id="RP-5-1", client_id="5"))) == []


def test_r1_champ_manquant():
    r = reponse()
    del r["extraits"]
    assert regles(vc.verifier(fichier(r))) == {"R1"}


def test_r2_source_incoherente():
    assert "R2" in regles(vc.verifier(fichier(reponse(source="simule"))))  # simule avec un modèle
    assert "R2" in regles(vc.verifier(fichier(reponse(model=None))))       # modele sans modèle
    mixte = reponse(source="mixte", questions=[question("Q1 ?"), question("Q2 ?"), question("Q3 ?", "prepare")])
    assert vc.verifier(fichier(mixte)) == []


def test_r3_trois_questions_qui_finissent_par_un_point_d_interrogation():
    assert "R3" in regles(vc.verifier(fichier(reponse(questions=[question("Q1 ?")]))))
    assert "R3" in regles(vc.verifier(fichier(reponse(questions=[question("Q1 ?"), question("Q2 ?"), question("Q3")]))))


def test_r4_sans_extrait_refusee():
    assert "R4" in regles(vc.verifier(fichier(reponse(extraits=[]))))
    assert "R4" in regles(vc.verifier(fichier(reponse(extraits=[{"section": "Projets", "texte": "", "score": 0.5}]))))


def test_r5_date_sans_fuseau_refusee():
    assert "R5" in regles(vc.verifier(fichier(reponse(genere_le="2026-12-01 10:02"))))


def test_r6_validee_doit_dire_qui_quand_et_quelle_section():
    assert "R6" in regles(vc.verifier(fichier(reponse(statut="validee"))))
    sans_section = validee()
    sans_section["questions"][0]["justifiee_par"] = "Une section inventée"
    assert "R6" in regles(vc.verifier(fichier(sans_section)))
    preparee = validee(source="mixte")
    preparee["questions"][2] = question("Q3 ?", "prepare", vc.JUSTIF_PREPAREE)
    assert vc.verifier(fichier(preparee)) == []


def test_r7_un_role_pas_un_nom():
    assert "R7" in regles(vc.verifier(fichier(validee(verifie_par="Ossama"))))


def test_r8_doublons():
    assert "R8" in regles(vc.verifier(fichier(reponse(), reponse())))
    assert "R8" in regles(vc.verifier(fichier(validee(), validee(id="RP-4-2"))))


def test_r9_demo_exige_tout_relu():
    assert "R9" in regles(vc.verifier(fichier(validee(), reponse(id="RP-5-1", client_id="5")), demo=True))
    assert vc.verifier(fichier(validee(), reponse(id="RP-5-1", client_id="5", statut="rejetee")), demo=True) == []


def test_libelle_dit_que_c_est_une_demo():
    texte = vc.libelle(validee())
    assert "pré-générée le 01/12/2026 à 10:02 par le modèle qwen2.5:1.5b" in texte
    assert "Relue par l'équipe Data le 01/12/2026" in texte
    assert "pas générée en direct" in texte
    assert "Pas encore relue" in vc.libelle(reponse())


def test_sql_echappe_les_apostrophes():
    r = validee()
    r["questions"][0]["question"] = "Quel est l'objectif ?"
    sql = vc.vers_sql(fichier(r))
    assert "l''objectif" in sql and sql.count("INSERT INTO reponses_precalculees") == 1


# --- precalculer.py contre une fausse API RAG ---------------------------------------------

class FausseAPI(BaseHTTPRequestHandler):
    appels = []

    def log_message(self, *args):
        pass

    def envoyer(self, corps, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(corps).encode("utf-8"))

    def do_GET(self):
        if self.path == "/health":
            self.envoyer({"llm_model": "qwen2.5:1.5b", "embed_model": "nomic-embed-text"})
        elif self.path == "/clients":
            self.envoyer([{"id": "4", "name": "PepsiCo", "sector": "Boissons"}, {"id": "5", "name": "Danone", "sector": "Laitier"}])

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FausseAPI.appels.append((corps, self.headers.get("x-api-key")))
        cid = {"PepsiCo": "4", "Danone": "5"}[corps["client"]]
        self.envoyer({"client_id": cid, "client": corps["client"], "source": "mixte", "model": "qwen2.5:1.5b",
                      "duree_s": 38.0, "extraits": EXTRAITS,
                      "questions": [{"question": "Q1 ?", "objectif": "o", "information_recherchee": "Budget", "origine": "modele"},
                                    {"question": "Q2 ?", "objectif": "o", "information_recherchee": "Délai", "origine": "modele"},
                                    {"question": "Q3 ?", "objectif": "o", "information_recherchee": "Besoin réel", "origine": "prepare"}]})


@pytest.fixture
def api():
    FausseAPI.appels = []
    serveur = HTTPServer(("127.0.0.1", 0), FausseAPI)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{serveur.server_port}"
    serveur.shutdown()


def test_precalculer_garde_l_origine(api, tmp_path, monkeypatch):
    monkeypatch.setenv("API_KEY", "cle-test")
    sortie = tmp_path / "cache.json"
    assert precalculer.main(["--api", api, "--sortie", str(sortie)]) == 0
    donnees = json.loads(sortie.read_text(encoding="utf-8"))
    assert vc.verifier(donnees) == []
    r = donnees["reponses"][0]
    assert r["statut"] == "a_verifier" and r["modele_embeddings"] == "nomic-embed-text"
    assert r["demande"] == {"client": "PepsiCo"} and r["extraits"] == EXTRAITS
    assert [q["justifiee_par"] for q in r["questions"]] == [None, None, vc.JUSTIF_PREPAREE]
    assert all(cle == "cle-test" for _, cle in FausseAPI.appels)  # la clé est bien envoyée


def test_precalculer_ne_perd_pas_la_relecture(api, tmp_path):
    sortie = tmp_path / "cache.json"
    precalculer.main(["--api", api, "--sortie", str(sortie), "--clients", "PepsiCo"])
    donnees = json.loads(sortie.read_text(encoding="utf-8"))
    r = donnees["reponses"][0]
    r.update(statut="validee", verifie_par="Data", verifie_le="2026-12-01T11:00:00+01:00")
    r["questions"][0]["justifiee_par"] = r["questions"][1]["justifiee_par"] = "Projets"
    sortie.write_text(json.dumps(donnees), encoding="utf-8")

    precalculer.main(["--api", api, "--sortie", str(sortie)])  # 2e passage : PepsiCo gardé, Danone ajouté
    apres = json.loads(sortie.read_text(encoding="utf-8"))
    assert [(r["id"], r["statut"]) for r in apres["reponses"]] == [("RP-4-1", "validee"), ("RP-5-1", "a_verifier")]
    assert len(FausseAPI.appels) == 2  # PepsiCo n'a pas été redemandé

    precalculer.main(["--api", api, "--sortie", str(sortie), "--clients", "Danone"])  # Danone pas relu : remplacé
    ids = [r["id"] for r in json.loads(sortie.read_text(encoding="utf-8"))["reponses"]]
    assert ids == ["RP-4-1", "RP-5-2"]


def test_precalculer_api_absente(tmp_path, capsys):
    assert precalculer.main(["--api", "http://127.0.0.1:9", "--sortie", str(tmp_path / "x.json")]) == 2
    assert "ne répond pas" in capsys.readouterr().out
