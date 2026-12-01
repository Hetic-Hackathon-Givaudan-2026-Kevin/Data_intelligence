"""Évalue la pertinence de la détection des opportunités (data/demo_v2/detection.py) sur le jeu
annoté data/eval_detection (4 spécialités, 24 clients fictifs).

Usage, depuis la racine du repo :
    python data/eval_detection/generer_jeu.py      # si le jeu a changé
    python data/eval_detection/evaluer_detection.py
    python data/eval_detection/evaluer_detection.py --controle   # jeu de contrôle (controle/)

Écrit resultats_detection.json et resultats_detection.md à côté de ce script.

Méthode :
- le moteur est lancé client par client (un plantage ne fait tomber qu'un client) ;
- une opportunité détectée est juste si sa catégorie est attendue pour ce client (appariement 1 pour 1) ;
- précision = justes / détectées ; rappel = justes / attendues ; F1 = moyenne harmonique ;
- un piège est respecté si son signal ne déclenche aucune opportunité ;
- le statut (detected / to_qualify) des opportunités justes est vérifié à part.
"""

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parents[1]


def _module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


detection = _module(RACINE / "data" / "demo_v2" / "detection.py", "detection")


def lire(nom, dossier=DOSSIER):
    return json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))


def ratio(a, b):
    return round(a / b, 3) if b else None


def f1(p, r):
    return round(2 * p * r / (p + r), 3) if p and r else 0.0


def evaluer_client(client, projets, signaux, attendu, regles):
    """Compare la sortie du moteur à l'attendu pour un client."""
    prj = [p for p in projets if p["client_id"] == client["id"]]
    sig = [s for s in signaux if s["pour_client"] == client["id"]]
    erreur = None
    try:
        detectees, _ = detection.detecter([client], prj, sig, regles)
    except ValueError as e:
        detectees, erreur = [], str(e)

    restantes = list(detectees)
    lignes = []
    for att in attendu["opportunites"]:
        trouvee = next((o for o in restantes if o["category"] == att["category"]), None)
        if trouvee:
            restantes.remove(trouvee)
        lignes.append({"resultat": "juste" if trouvee else "manquee", "category": att["category"],
                       "type_cas": att["type_cas"],
                       "statut_juste": trouvee["status"] == att["status"] if trouvee else None,
                       "rule_id": trouvee["rule_id"] if trouvee else None})
    pieges = {p["signal_id"]: p["type_cas"] for p in attendu["pieges"]}
    for o in restantes:
        cause = next((pieges[s] for s in o["signal_ids"] if s in pieges), "hors_attendu")
        lignes.append({"resultat": "en_trop", "category": o["category"], "type_cas": cause,
                       "statut_juste": None, "rule_id": o["rule_id"]})
    # un signal de marché ne crée jamais d'opportunité : seuls les signaux du client déclenchent
    propres = {s["id"] for s in sig if s["client_id"] is not None}
    declencheurs = {s for o in detectees for s in o["signal_ids"] if s in propres}
    pieges_res = [{"signal_id": s, "type_cas": t, "respecte": s not in declencheurs and erreur is None}
                  for s, t in pieges.items()]
    return {"client_id": client["id"], "client": client["name"], "specialite": client["sector"],
            "plantage": erreur, "lignes": lignes, "pieges": pieges_res}


def agreger(resultats):
    n = defaultdict(int)
    for r in resultats:
        for l in r["lignes"]:
            n[l["resultat"]] += 1
            if l["statut_juste"]:
                n["statut_juste"] += 1
        n["pieges"] += len(r["pieges"])
        n["pieges_respectes"] += sum(p["respecte"] for p in r["pieges"])
        n["plantages"] += bool(r["plantage"])
    p, rap = ratio(n["juste"], n["juste"] + n["en_trop"]), ratio(n["juste"], n["juste"] + n["manquee"])
    return {"attendues": n["juste"] + n["manquee"], "detectees": n["juste"] + n["en_trop"],
            "justes": n["juste"], "manquees": n["manquee"], "en_trop": n["en_trop"],
            "precision": p, "rappel": rap, "f1": f1(p, rap),
            "statut_juste": n["statut_juste"], "pieges": n["pieges"],
            "pieges_respectes": n["pieges_respectes"], "clients_plantes": n["plantages"]}


def par_type(resultats):
    t = defaultdict(lambda: {"total": 0, "ok": 0})
    for r in resultats:
        for l in r["lignes"]:
            if l["resultat"] != "en_trop":
                t[l["type_cas"]]["total"] += 1
                t[l["type_cas"]]["ok"] += l["resultat"] == "juste"
        for p in r["pieges"]:
            t[p["type_cas"]]["total"] += 1
            t[p["type_cas"]]["ok"] += p["respecte"]
    return dict(t)


def lancement_global(clients, projets, signaux, regles):
    """Le moteur tel qu'appelé en production : tous les clients d'un coup."""
    try:
        opps, _ = detection.detecter(clients, projets, signaux, regles)
        return {"plante": False, "opportunites": len(opps), "erreur": None}
    except ValueError as e:
        return {"plante": True, "opportunites": 0, "erreur": str(e)}


def evaluer(dossier=DOSSIER):
    """dossier : DOSSIER (jeu principal, 24 clients) ou DOSSIER / "controle" (jeu de contrôle, 12 clients)."""
    clients, projets, signaux = (lire(n, dossier) for n in ("clients", "projects", "signals"))
    attendu = {a["client_id"]: a for a in lire("attendu", dossier)}
    regles = detection.charger_regles()
    resultats = [evaluer_client(c, projets, signaux, attendu[c["id"]], regles) for c in clients]
    specialites = list(dict.fromkeys(c["sector"] for c in clients))
    return {
        "moteur": "data/demo_v2/detection.py + regles_detection.json",
        "global": agreger(resultats),
        "par_specialite": {s: agreger([r for r in resultats if r["specialite"] == s]) for s in specialites},
        "par_type_de_cas": par_type(resultats),
        "lancement_global": lancement_global(clients, projets, signaux, regles),
        "detail": resultats,
    }


def pct(x):
    return "–" if x is None else f"{x * 100:.0f} %"


def rapport_md(res):
    g = res["global"]
    out = ["# Évaluation de la détection des opportunités, par spécialité", "",
           f"Jeu fictif : {len(res['detail'])} clients, 4 spécialités Givaudan (3 Taste & Wellbeing, 1 Fragrance & Beauty), "
           f"{g['attendues']} opportunités attendues et {g['pieges']} pièges. Moteur : {res['moteur']}.",
           "Généré par `data/eval_detection/evaluer_detection.py`.", "",
           "## Résultat par spécialité", "",
           "| Spécialité | Attendues | Détectées | Justes | Précision | Rappel | F1 | Pièges respectés | Clients plantés |",
           "|---|---|---|---|---|---|---|---|---|"]
    for s, a in list(res["par_specialite"].items()) + [("**Total**", g)]:
        out.append(f"| {s} | {a['attendues']} | {a['detectees']} | {a['justes']} | {pct(a['precision'])} | "
                   f"{pct(a['rappel'])} | {a['f1']:.2f} | {a['pieges_respectes']}/{a['pieges']} | {a['clients_plantes']} |")
    out += ["", f"Statut juste (detected / to_qualify) sur les opportunités justes : {g['statut_juste']}/{g['justes']}.",
            "", "## Résultat par type de cas", "", "| Type de cas | Nature | Réussis |", "|---|---|---|"]
    gen = _module(DOSSIER / "generer_jeu.py", "generer_jeu")
    for t, v in sorted(res["par_type_de_cas"].items(), key=lambda kv: (gen.TYPES_CAS[kv[0]], kv[0])):
        out.append(f"| {t} | {gen.TYPES_CAS[t]} | {v['ok']}/{v['total']} |")
    lg = res["lancement_global"]
    out += ["", f"## Lancement sur les {len(res['detail'])} clients d'un coup", "",
            f"Plantage : {'oui' if lg['plante'] else 'non'}." + (f" Erreur : « {lg['erreur']} »" if lg["erreur"] else ""),
            "", "## Erreurs, client par client", "", "| Client | Spécialité | Erreur | Catégorie | Type de cas |",
            "|---|---|---|---|---|"]
    for r in res["detail"]:
        if r["plantage"]:
            out.append(f"| {r['client_id']} {r['client']} | {r['specialite']} | plantage | – | {r['plantage'][:80]}… |")
        for l in r["lignes"]:
            if l["resultat"] != "juste" and not r["plantage"]:
                out.append(f"| {r['client_id']} {r['client']} | {r['specialite']} | {l['resultat']} | {l['category']} | {l['type_cas']} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import sys
    cible = DOSSIER / "controle" if "--controle" in sys.argv else DOSSIER
    res = evaluer(cible)
    (cible / "resultats_detection.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n",
                                                         encoding="utf-8", newline="\n")
    (cible / "resultats_detection.md").write_text(rapport_md(res), encoding="utf-8", newline="\n")
    g = res["global"]
    print(f"Précision {pct(g['precision'])}, rappel {pct(g['rappel'])}, F1 {g['f1']:.2f}, "
          f"pièges {g['pieges_respectes']}/{g['pieges']}, clients plantés {g['clients_plantes']}")
