"""Lance les tests de la Mission 2 sur l'API IA locale et enregistre les traces.

Usage (API déjà lancée sur http://localhost:8000) :
    python docs/m2_amir/lancer_tests.py --etiquette avant
    python docs/m2_amir/lancer_tests.py --etiquette apres --ids I2 H1 P3
    python docs/m2_amir/lancer_tests.py --etiquette variabilite --ids H1 --repetitions 3

La clé est lue dans ia/.env (sinon dans la variable API_KEY). Elle n'apparaît jamais dans les traces.
Avant les tests, le script vérifie que l'API et Ollama répondent, que le modèle est installé
et que la clé est acceptée : sinon il s'arrête, pour ne pas produire des traces faussées.
Le script n'écrit aucun verdict : le verdict se décide en comparant « observé » et « attendu ».
"""

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

import httpx

ICI = Path(__file__).parent
RACINE = ICI.parent.parent
URL = os.environ.get("API_URL", "http://localhost:8000")
CONFIG_VISIBLE = ("MODEL", "AI_TIMEOUT", "OLLAMA_URL")  # jamais API_KEY


def lire_env() -> dict[str, str]:
    """Lit ia/.env en tolérant un BOM Windows, des espaces et des guillemets."""
    env = RACINE / "ia" / ".env"
    valeurs = {}
    if env.exists():
        for ligne in env.read_text(encoding="utf-8-sig").splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#") or "=" not in ligne:
                continue
            nom, valeur = ligne.split("=", 1)
            valeurs[nom.strip()] = valeur.strip().strip('"').strip("'")
    return valeurs


def lire_cle(env: dict[str, str]) -> str:
    cle = env.get("API_KEY") or os.environ.get("API_KEY")
    if not cle:
        raise SystemExit("API_KEY introuvable (ni dans ia/.env, ni en variable d'environnement)")
    return cle


def verifier_avant_de_lancer(cle: str, env: dict[str, str]) -> dict:
    try:
        sante = httpx.get(URL + "/health", timeout=10).json()
    except Exception as e:
        raise SystemExit(f"L'API ne répond pas sur {URL} : {e}\n"
                         "Lance-la depuis le dossier ia : uvicorn main:app --env-file .env --port 8000")
    if sante.get("ollama") != "ok":
        raise SystemExit("Ollama ne répond pas : lance « ollama serve » dans un autre terminal, puis relance ce script.")
    modele = sante.get("model", "")
    try:
        tags = httpx.get(env.get("OLLAMA_URL", "http://localhost:11434").rstrip("/") + "/api/tags", timeout=5).json()
        installes = {m.get("name") for m in tags.get("models", [])} | {m.get("model") for m in tags.get("models", [])}
        if modele not in installes and f"{modele}:latest" not in installes:
            raise SystemExit(f"Le modèle {modele} n'est pas installé dans Ollama : lance « ollama pull {modele} ».")
    except (httpx.HTTPError, ValueError):
        pass  # /health a déjà confirmé qu'Ollama répond
    r = httpx.get(URL + "/justification/opp-1a", headers={"x-api-key": cle}, timeout=10)
    if r.status_code == 401:
        raise SystemExit("Clé refusée (401) : la clé de ia/.env n'est pas celle de l'API. "
                         "Vérifie API_KEY dans ia/.env, puis relance l'API.")
    return sante


def masquer(texte: str, cle: str) -> str:
    return texte.replace(cle, "[CLE MASQUEE]") if len(cle) >= 8 else texte


def lancer(test: dict, cle: str) -> dict:
    entetes = {"x-api-key": test.get("cle", cle)}
    debut = time.perf_counter()
    try:
        r = httpx.request(test["methode"], URL + test["route"], json=test.get("corps"),
                          headers=entetes, timeout=180)
        statut, brut = r.status_code, r.text
        try:
            observe = r.json()
        except ValueError:
            observe = brut
    except Exception as e:  # API arrêtée, délai dépassé...
        statut, observe = None, f"ERREUR : {type(e).__name__} : {e}"
    duree = round(time.perf_counter() - debut, 1)
    observe = json.loads(masquer(json.dumps(observe, ensure_ascii=False), cle))
    return {"statut_http": statut, "duree_s": duree, "observe": observe}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--etiquette", required=True, help="avant, apres, variabilite...")
    p.add_argument("--ids", nargs="*", help="ne lancer que ces tests (ex. I2 H1 P3)")
    p.add_argument("--repetitions", type=int, default=1)
    args = p.parse_args()

    env = lire_env()
    cle = lire_cle(env)
    plan = json.loads((ICI / "plan_tests.json").read_text(encoding="utf-8"))["tests"]
    if args.ids:
        plan = [t for t in plan if t["id"] in args.ids]
    if not plan:
        raise SystemExit("Aucun test ne correspond à --ids")

    sante = verifier_avant_de_lancer(cle, env)
    config = {k: env[k] for k in CONFIG_VISIBLE if k in env}
    print(f"API OK, modèle {sante.get('model')}, délai IA {config.get('AI_TIMEOUT', '30 (défaut)')} s. "
          f"{len(plan)} test(s) x {args.repetitions} essai(s).")

    horodatage = datetime.now().strftime("%Y-%m-%d_%H-%M")
    resultats = {"etiquette": args.etiquette, "date": horodatage, "sante_api": sante,
                 "config_env": config, "tests": []}
    for t in plan:
        for n in range(1, args.repetitions + 1):
            print(f"{t['id']} (essai {n}) ...", end=" ", flush=True)
            res = lancer(t, cle)
            print(res["statut_http"], f"{res['duree_s']} s")
            resultats["tests"].append({
                "id": t["id"], "essai": n, "tache": t["tache"], "categorie": t["categorie"],
                "requete": {"methode": t["methode"], "route": t["route"], "corps": t.get("corps"),
                            "cle": "mauvaise clé volontaire" if "cle" in t else "clé de test"},
                "attendu": t["attendu"], **res, "verdict": "à remplir",
            })

    dossier = ICI / "resultats"
    dossier.mkdir(exist_ok=True)
    base = dossier / f"{args.etiquette}_{horodatage}"
    base.with_suffix(".json").write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [f"# Traces des tests ({args.etiquette}, {horodatage})", "",
          f"API : modèle {sante.get('model')}, Ollama {sante.get('ollama')}, "
          f"délai IA {config.get('AI_TIMEOUT', '30 (défaut)')} s. Données fictives, clé masquée.", ""]
    for r in resultats["tests"]:
        md += [f"## {r['id']} (essai {r['essai']}) - {r['categorie']}", "",
               f"**Requête** : `{r['requete']['methode']} {r['requete']['route']}` ({r['requete']['cle']})", ""]
        if r["requete"]["corps"]:
            md += ["```json", json.dumps(r["requete"]["corps"], ensure_ascii=False, indent=2), "```", ""]
        md += [f"**Attendu (écrit avant le test)** : {r['attendu']}", "",
               f"**Observé** : statut {r['statut_http']}, {r['duree_s']} s", "",
               "```json", json.dumps(r["observe"], ensure_ascii=False, indent=2), "```", "",
               "**Verdict** : à remplir", ""]
    base.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nTraces enregistrées : {base}.json et {base}.md")


if __name__ == "__main__":
    main()
