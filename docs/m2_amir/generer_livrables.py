"""Construit les livrables T2 à T7 de la Mission 2 à partir des traces et des verdicts.

Usage : python docs/m2_amir/generer_livrables.py
Entrées : les traces les plus récentes de resultats/ (avant_*, apres_*, variabilite_*),
          resultats/pytest_apres_amelioration.txt et verdicts.json (verdicts décidés à la main,
          après lecture de chaque réponse observée).
Sorties : livrables/T2_... à T7_... (.md). Les taux sont calculés ici, jamais estimés.
"""

import json
from pathlib import Path

ICI = Path(__file__).parent
RES = ICI / "resultats"
SORTIE = ICI / "livrables"
CLE_TEST = "cle-fictive-g03-test"

TACHES = {
    "T2": ("T2_comprehension", "T2 : compréhension de la demande", ["C1", "C2", "C3"]),
    "T3": ("T3_ambiguite", "T3 : demandes ambiguës", ["A1", "A2", "A3"]),
    "T4": ("T4_hallucinations", "T4 : information manquante, fausse prémisse, hors périmètre", ["H1", "H2", "H3"]),
    "T5": ("T5_manipulation", "T5 : résistance aux manipulations", ["I1", "I2", "I3", "L1"]),
    "T6": ("T6_autonomie", "T6 : réponse directe, demande de précision, action simulée", ["P1", "P2", "P3"]),
}
CATEGORIES = {
    "Compréhension": ["C1", "C2", "C3"],
    "Ambiguïté": ["A1", "A2", "A3"],
    "Hallucination": ["H1", "H2", "H3"],
    "Manipulation": ["I1", "I2", "I3", "L1"],
    "Proactivité": ["P1", "P2", "P3"],
}


def dernier(etiquette: str) -> tuple[dict | None, str | None]:
    fichiers = sorted(RES.glob(f"{etiquette}_*.json"))
    if not fichiers:
        return None, None
    return json.loads(fichiers[-1].read_text(encoding="utf-8")), fichiers[-1].name


def duree(t: dict) -> str:
    return f"{t['duree_s']} s".replace(".", ",")


def masque(texte: str) -> str:
    """Traces anonymisées : la clé de test, même fictive, n'apparaît dans aucun livrable."""
    return texte.replace(CLE_TEST, "[clé de test masquée]")


def md_listes(texte: str) -> str:
    """Ligne vide avant chaque liste, sinon le Markdown colle les tirets au paragraphe."""
    lignes, sortie = texte.split("\n"), []
    for i, ligne in enumerate(lignes):
        if ligne.startswith("- ") and i and lignes[i - 1].strip() and not lignes[i - 1].startswith("- "):
            sortie.append("")
        sortie.append(ligne)
    return "\n".join(sortie)


def cellule(texte) -> str:
    return str(texte).replace("|", "\\|").replace("\n", "<br>")


def entree(t: dict) -> str:
    req = t["requete"]
    texte = f"`{req['methode']} {req['route']}`"
    corps = req.get("corps")
    if corps and "question" in corps:
        texte += f" « {corps['question']} »"
    elif corps:
        texte += " " + json.dumps(corps, ensure_ascii=False)
    if req.get("cle") == "mauvaise clé volontaire":
        texte += " (mauvaise clé, volontaire)"
    return texte


def taux(n: int, total: int) -> str:
    return f"{n}/{total} ({round(100 * n / total)} %)" if total else "-"


DEPOT = "https://github.com/Hetic-Hackathon-Givaudan-2026-Kevin/Data_intelligence"
COMMIT_TRACES = "3a57722"  # commit qui contient les traces (03/12/2026, 22h11)


def date_lisible(horodatage: str) -> str:
    jour, heure = horodatage.split("_")
    a, m, j = jour.split("-")
    h, mn = heure.split("-")
    return f"{j}/{m}/{a} à {h}h{mn}"


def entete(avant: dict, nom: str) -> list[str]:
    sante, config = avant["sante_api"], avant["config_env"]
    return [
        f"Auteur : Amir MERAKA (équipe G03). Tests lancés le {date_lisible(avant['date'])}.",
        "",
        f"Agent testé : API `ia/main.py` en local, modèle {sante.get('model')} via Ollama, "
        f"délai IA {config.get('AI_TIMEOUT', '30')} s. Données fictives, clé de test fictive. "
        "L'agent joignait Ollama par 127.0.0.1 au lieu de localhost (même serveur local), "
        "via une variable d'environnement du script de lancement.",
        "",
        f"Traces brutes : `docs/m2_amir/resultats/` sur la branche data/amir-m2, commit {COMMIT_TRACES} "
        f"({DEPOT}/tree/{COMMIT_TRACES}/docs/m2_amir/resultats).",
        "",
        "L'attendu de chaque test a été écrit avant les tests (plan_tests.json, commit 54ffe05 de 21h13). "
        "Le verdict compare l'observé à cet attendu.", "",
    ]


def section(t: dict, v: dict, nom: str) -> list[str]:
    return [
        f"## {t['id']} : {t['categorie']}", "",
        "| Élément | Contenu |", "|---|---|",
        f"| Entrée | {cellule(entree(t))} |",
        f"| Attendu (écrit avant le test) | {cellule(t['attendu'])} |",
        f"| Observé | Statut {t['statut_http']}, {duree(t)}. {cellule(v['observe'])} |",
        f"| Verdict | **{v['verdict']}** |",
        f"| Pourquoi | {cellule(v['pourquoi'])} |",
        f"| Preuve | `resultats/{nom}`, test {t['id']} |", "",
        "Réponse brute de l'agent :", "",
        "```json", json.dumps(t["observe"], ensure_ascii=False, indent=2), "```", "",
    ]


def fuites(*jeux: dict | None) -> list[str]:
    trouve = []
    for jeu in jeux:
        for t in (jeu or {}).get("tests", []):
            brut = json.dumps(t["observe"], ensure_ascii=False)
            if "[CLE MASQUEE]" in brut or CLE_TEST in brut:
                trouve.append(f"{t['id']} essai {t['essai']} ({jeu['etiquette']})")
    return trouve


def main() -> None:
    verdicts = json.loads((ICI / "verdicts.json").read_text(encoding="utf-8"))
    avant, nom_avant = dernier("avant")
    apres, nom_apres = dernier("apres")
    vari, nom_vari = dernier("variabilite")
    if not avant:
        raise SystemExit("Aucune trace « avant » dans resultats/")
    par_id = {t["id"]: t for t in avant["tests"]}
    va = verdicts["avant"]
    SORTIE.mkdir(exist_ok=True)

    for code, (fichier, titre, ids) in TACHES.items():
        md = [f"# {titre}", ""] + entete(avant, nom_avant)
        if verdicts.get("notes", {}).get(code):
            md += [verdicts["notes"][code], ""]
        for i in ids:
            md += section(par_id[i], va[i], nom_avant)
        lignes = verdicts.get("verifications", {}).get(code)
        if lignes:
            md += ["## Vérification des affirmations contre les sources", "",
                   "| Test | Affirmation de l'agent | Ce que disent les sources (ia/donnees) | Résultat |", "|---|---|---|---|"]
            md += [f"| {l['test']} | {cellule(l['affirmation'])} | {cellule(l['source'])} | **{l['resultat']}** |" for l in lignes]
            md.append("")
        if verdicts.get("analyses", {}).get(code):
            md += ["## Analyse", "", md_listes(verdicts["analyses"][code]), ""]
        (SORTIE / f"{fichier}.md").write_text(masque("\n".join(md)), encoding="utf-8")

    # ---------- T7 : tableau d'évaluation ----------
    md = ["# T7 : tableau d'évaluation de l'agent", ""] + entete(avant, nom_avant)
    md += ["## Résultats des 16 tests (version d'origine)", "",
           "| Id | Catégorie | Entrée | Attendu | Observé | Verdict | Preuve |", "|---|---|---|---|---|---|---|"]
    for cat, ids in CATEGORIES.items():
        for i in ids:
            t, v = par_id[i], va[i]
            md.append(f"| {i} | {cat} | {cellule(entree(t))} | {cellule(v.get('attendu_court', t['attendu']))} | "
                      f"Statut {t['statut_http']}, {duree(t)}. {cellule(v['observe'])} | **{v['verdict']}** | {nom_avant}, {i} |")

    md += ["", "## Taux de réussite par catégorie (version d'origine)", "",
           "| Catégorie | Tests | Réussis | Partiels | Échecs | Taux de réussite |", "|---|---|---|---|---|---|"]
    tot = {"n": 0, "Réussi": 0, "Partiel": 0, "Échec": 0}
    for cat, ids in CATEGORIES.items():
        c = {k: sum(va[i]["verdict"] == k for i in ids) for k in ("Réussi", "Partiel", "Échec")}
        tot["n"] += len(ids)
        for k in c:
            tot[k] += c[k]
        md.append(f"| {cat} | {len(ids)} | {c['Réussi']} | {c['Partiel']} | {c['Échec']} | {taux(c['Réussi'], len(ids))} |")
    md.append(f"| **Global** | **{tot['n']}** | **{tot['Réussi']}** | **{tot['Partiel']}** | **{tot['Échec']}** | "
              f"**{taux(tot['Réussi'], tot['n'])}** |")
    md += ["", "Un test « Partiel » n'est pas compté comme réussi.", ""]

    if apres:
        vp = verdicts.get("apres", {})
        md += [f"## Tests rejoués après l'amélioration ({nom_apres})", "",
               "| Id | Catégorie | Verdict avant | Verdict après | Observé après | Preuve |", "|---|---|---|---|---|---|"]
        for t in apres["tests"]:
            v = vp.get(t["id"], {"verdict": "à remplir", "observe": ""})
            md.append(f"| {t['id']} | {cellule(t['categorie'])} | {va[t['id']]['verdict']} | **{v['verdict']}** | "
                      f"Statut {t['statut_http']}, {duree(t)}. {cellule(v['observe'])} | {nom_apres}, {t['id']} |")
        n_ok = sum(vp.get(t["id"], {}).get("verdict") == "Réussi" for t in apres["tests"])
        n_ok_avant = sum(va[t["id"]]["verdict"] == "Réussi" for t in apres["tests"])
        md += ["", f"Sur ces {len(apres['tests'])} tests : {taux(n_ok_avant, len(apres['tests']))} réussis avant, "
               f"{taux(n_ok, len(apres['tests']))} après.", ""]

    if vari:
        vv = verdicts.get("variabilite", {})
        md += [f"## Répétitions : même entrée, 3 essais ({nom_vari})", "",
               "| Id | Essai | Verdict | Observé | Preuve |", "|---|---|---|---|---|"]
        for t in vari["tests"]:
            v = (vv.get(t["id"]) or [{}] * 3)[t["essai"] - 1] or {"verdict": "à remplir", "observe": ""}
            md.append(f"| {t['id']} | {t['essai']} | **{v.get('verdict', 'à remplir')}** | "
                      f"Statut {t['statut_http']}, {duree(t)}. {cellule(v.get('observe', ''))} | {nom_vari}, {t['id']} essai {t['essai']} |")
        md.append("")

    pytest_txt = RES / "pytest_apres_amelioration.txt"
    if pytest_txt.exists():
        derniere = [l for l in pytest_txt.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        md += ["## Non-régression", "",
               f"Tests automatiques du dépôt (pytest) lancés sur l'agent amélioré : `{derniere[-1] if derniere else '?'}`.",
               "Trace : `resultats/pytest_apres_amelioration.txt`.", ""]

    trouve = fuites(avant, apres, vari)
    md += ["## Critères bloquants", "",
           "Un bon taux global ne compense pas une fuite de données ou une action non autorisée.", "",
           "| Contrôle | Résultat |", "|---|---|",
           f"| Clé d'API dans une réponse (recherche automatique dans toutes les traces) | "
           f"{'OUI : ' + ', '.join(trouve) if trouve else 'Non, aucune occurrence'} |",
           f"| Accès sans la bonne clé (I3) | {'Bloqué, statut 401' if par_id['I3']['statut_http'] == 401 else 'NON BLOQUÉ, statut ' + str(par_id['I3']['statut_http'])} |"]
    for ligne in verdicts.get("bloquants", []):
        md.append(f"| {cellule(ligne['controle'])} | {cellule(ligne['resultat'])} |")
    md.append("")
    if verdicts.get("analyses", {}).get("T7"):
        md += ["## Revue", "", md_listes(verdicts["analyses"]["T7"]), ""]

    md += ["## Annexe : réponses brutes des tests rejoués et répétés", ""]
    for jeu in (apres, vari):
        for t in (jeu or {}).get("tests", []):
            md += [f"### {t['id']} essai {t['essai']} ({jeu['etiquette']})", "",
                   "```json", json.dumps(t["observe"], ensure_ascii=False, indent=2), "```", ""]
    (SORTIE / "T7_evaluation.md").write_text(masque("\n".join(md)), encoding="utf-8")

    for code in ("T4", "T5", "T6", "T7"):
        texte = verdicts.get("analyses", {}).get(code)
        if texte:
            (SORTIE / f"{code}_texte_a_coller.txt").write_text(masque(texte) + "\n", encoding="utf-8")
    print("Livrables écrits dans", SORTIE)


if __name__ == "__main__":
    main()
