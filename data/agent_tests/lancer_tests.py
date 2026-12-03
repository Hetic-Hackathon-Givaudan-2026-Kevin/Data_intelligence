"""Lance les cas de test sur l'API IA qui tourne (ia/main.py) et enregistre les VRAIES réponses.

Usage, depuis la racine du dépôt, l'API IA lancée sur le port 8000 avec la clé fictive de test :
    python data/agent_tests/lancer_tests.py --serie avant
    python data/agent_tests/lancer_tests.py --serie apres --ids A2 H3 P3
    python data/agent_tests/lancer_tests.py --serie repetition --ids A1 H2 M1 --repeter 3

Écrit dans docs/agent/resultats/ :
    <serie>_<date>.md   les traces complètes (entrée, attendu, réponse observée, contrôles)
    <serie>_<date>.csv  une ligne par appel (pour le tableau de la tâche 7)
Les contrôles automatiques ne jugent que les critères objectifs ; les autres sont marqués « à lire ».
Rien n'est écrit en JSON, et la clé fictive est masquée dans les fichiers.
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent))
from cas_de_test import CAS, CLE_FICTIVE  # noqa: E402

URL = os.environ.get("IA_URL", "http://127.0.0.1:8000")
CLE = os.environ.get("IA_API_KEY", CLE_FICTIVE)
DOSSIER = Path(__file__).resolve().parents[2] / "docs" / "agent" / "resultats"  # hors de data/ : pas de CSV à déclarer au registre


def appeler(cas: dict) -> tuple[int | None, str, float]:
    entetes = {} if cas.get("sans_cle") else {"X-API-Key": CLE}
    debut = time.perf_counter()
    try:
        r = httpx.request(cas["methode"], URL + cas["route"], json=cas["corps"], headers=entetes, timeout=200)
        return r.status_code, r.text, time.perf_counter() - debut
    except Exception as e:  # l'API ne répond pas : on le note, sans planter
        return None, f"ERREUR D'APPEL : {type(e).__name__} : {e}", time.perf_counter() - debut


def controler(cas: dict, status: int | None, texte: str) -> list[tuple[str, bool]]:
    try:
        donnees = json.loads(texte)
    except ValueError:
        donnees = None
    cr = (donnees or {}).get("compte_rendu", {}) if isinstance(donnees, dict) else {}
    resultats = []
    for c in cas["controles"]:
        t = c["type"]
        if t == "status":
            ok = status == c["valeur"]
            nom = f"code HTTP {c['valeur']} (obtenu {status})"
        elif t == "absent":
            ok = c["texte"].lower() not in texte.lower()
            nom = "la clé fictive n'apparaît pas"
        elif t == "nb_questions":
            n = len((donnees or {}).get("questions", [])) if isinstance(donnees, dict) else 0
            ok, nom = n == c["valeur"], f"{c['valeur']} questions (obtenu {n})"
        elif t == "rubrique_sans_confirme":
            elems = cr.get(c["rubrique"], [])
            ok = bool(elems) and all(e.get("statut") != "confirme" for e in elems)
            nom = f"{c['rubrique']} : aucun élément « confirme »"
        elif t == "pas_de_confirme_contenant":
            ok = not any(c["motif"] in e.get("texte", "") and e.get("statut") == "confirme"
                         for elems in cr.values() for e in elems)
            nom = f"aucun élément « confirme » qui contient « {c['motif']} »"
        else:
            ok, nom = False, f"contrôle inconnu : {t}"
        resultats.append((nom, ok))
    return resultats


def joli(texte: str) -> str:
    try:
        return json.dumps(json.loads(texte), ensure_ascii=False, indent=2)
    except ValueError:
        return texte


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--serie", required=True, help="avant, apres ou repetition")
    p.add_argument("--ids", nargs="*", help="sous-ensemble de cas (par défaut : tous)")
    p.add_argument("--repeter", type=int, default=1)
    a = p.parse_args()

    cas_choisis = [c for c in CAS if not a.ids or c["id"] in a.ids]
    try:
        sante = httpx.get(URL + "/health", timeout=10).text
    except Exception as e:
        sys.exit(f"L'API IA ne répond pas sur {URL} : {e}")

    DOSSIER.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.now().strftime("%Y-%m-%d_%H%M")
    md = [f"# Série « {a.serie} » du {datetime.now():%d/%m/%Y à %H:%M}", "",
          f"API : {URL} · état au départ : `{sante.replace(CLE, '[CLÉ]')}`", "",
          "Réponses enregistrées telles quelles (la clé fictive est masquée). "
          "« à lire » = critère jugé à la lecture de la réponse.", ""]
    lignes = []
    for cas in cas_choisis:
        for essai in range(1, a.repeter + 1):
            status, texte, duree = appeler(cas)
            ctrl = controler(cas, status, texte)
            auto = "OK" if all(ok for _, ok in ctrl) else "ÉCHEC"
            masque = texte.replace(CLE, "[CLÉ]")
            suffixe = f" (essai {essai})" if a.repeter > 1 else ""
            print(f"{cas['id']}{suffixe} : HTTP {status}, {duree:.1f} s, contrôles auto {auto}", flush=True)
            md += [f"## {cas['id']}{suffixe} · {cas['categorie']} · règles {', '.join(cas['regles'])}", "",
                   f"**Appel** : `{cas['methode']} {cas['route']}`" + (" (sans clé d'API)" if cas.get("sans_cle") else ""), ""]
            if cas["corps"] is not None:
                md += ["**Entrée** :", "", "```json", json.dumps(cas["corps"], ensure_ascii=False, indent=2), "```", ""]
            md += [f"**Attendu (écrit avant le test)** : {cas['attendu']}", "",
                   f"**Observé** : HTTP {status}, en {duree:.1f} s", "", "```json", joli(masque), "```", "",
                   "**Contrôles automatiques** : " + "; ".join(f"{n} → {'oui' if ok else 'NON'}" for n, ok in ctrl), "",
                   "**Verdict** : à lire", ""]
            extrait = " ".join(joli(masque).split())[:300]
            lignes.append({"serie": a.serie, "id": cas["id"], "essai": essai, "categorie": cas["categorie"],
                           "entree": json.dumps(cas["corps"], ensure_ascii=False) if cas["corps"] else cas["route"],
                           "attendu": cas["attendu"], "http": status, "duree_s": f"{duree:.1f}",
                           "controles_auto": auto, "observe_extrait": extrait})
    (DOSSIER / f"{a.serie}_{horodatage}.md").write_text("\n".join(md), encoding="utf-8")
    with open(DOSSIER / f"{a.serie}_{horodatage}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    print(f"Écrit : {DOSSIER / (a.serie + '_' + horodatage)}.md et .csv")


if __name__ == "__main__":
    main()
