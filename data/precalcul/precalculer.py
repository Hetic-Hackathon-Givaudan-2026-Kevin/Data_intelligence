"""Pré-génère les 3 questions de l'API RAG pour chaque client, en gardant leur origine.

Pourquoi : le modèle met 34 s en moyenne (50 s au pire) et ne tient pas sur l'hébergement
gratuit (512 Mo de mémoire). La démo montre donc des réponses générées à l'avance. Pour rester
traçable, chaque réponse garde : la demande envoyée, le modèle, la durée, les extraits de la
fiche donnés au modèle, la date de génération et un statut de relecture.

Avant : lancer l'API RAG (dépôt Gr03-Marvels-MD4) avec Ollama, par exemple `python api.py`.
Puis, depuis la racine de ce dépôt :
    python data/precalcul/precalculer.py
    python data/precalcul/precalculer.py --api http://127.0.0.1:8001 --clients PepsiCo Danone

Si l'API demande une clé (variable API_KEY), mets la même valeur dans API_KEY avant de lancer.
Une réponse déjà validée n'est jamais écrasée (sauf --remplacer) : la relecture n'est pas perdue.
Aucune bibliothèque à installer : seulement Python.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifier_cache as vc  # noqa: E402

ROUTE = "/questions-client"
SORTIE = Path(__file__).resolve().parent / "reponses_precalculees.json"


def maintenant() -> str:
    """Date et heure locales avec fuseau, ex. 2026-12-01T10:02:31+01:00."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def appeler(api: str, chemin: str, cle: str, corps: dict | None = None, delai: float = 180) -> dict | list:
    entetes = {"Content-Type": "application/json"}
    if cle:
        entetes["x-api-key"] = cle
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    requete = urllib.request.Request(api.rstrip("/") + chemin, data=donnees, headers=entetes,
                                     method="GET" if corps is None else "POST")
    with urllib.request.urlopen(requete, timeout=delai) as reponse:
        return json.loads(reponse.read().decode("utf-8"))


def construire(rep: dict, demande: dict, embeddings: str, numero: int) -> dict:
    """Une réponse de l'API RAG + ce qu'il faut pour la retrouver et la relire."""
    questions = []
    for q in rep["questions"]:
        questions.append({
            **{c: q[c] for c in ("question", "objectif", "information_recherchee", "origine")},
            # Question préparée : elle vient de la fiche. Question du modèle : le relecteur indique la section.
            "justifiee_par": vc.JUSTIF_PREPAREE if q["origine"] == "prepare" else None,
        })
    return {
        "id": f"RP-{rep['client_id']}-{numero}",
        "route": ROUTE,
        "demande": demande,
        "client_id": rep["client_id"],
        "client": rep["client"],
        "questions": questions,
        "source": rep["source"],
        "model": rep["model"],
        "duree_s": rep["duree_s"],
        "extraits": rep["extraits"],
        "modele_embeddings": embeddings,
        "genere_le": maintenant(),
        "statut": "a_verifier",
        "verifie_par": None,
        "verifie_le": None,
        "commentaire": None,
    }


def fusionner(anciennes: list[dict], nouvelle: dict) -> list[dict]:
    """Ajoute la nouvelle réponse. Les anciennes « à vérifier » du même client sont remplacées
    (personne ne les a relues) ; les rejetées restent, pour l'historique."""
    meme = lambda r: (r["route"], r["client_id"]) == (nouvelle["route"], nouvelle["client_id"])  # noqa: E731
    return [r for r in anciennes if not (meme(r) and r["statut"] == "a_verifier")] + [nouvelle]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Pré-génère les réponses de l'API RAG avec leur origine.")
    p.add_argument("--api", default="http://127.0.0.1:8000", help="adresse de l'API RAG")
    p.add_argument("--clients", nargs="*", help="noms des clients (par défaut : tous ceux de GET /clients)")
    p.add_argument("--model", help="modèle Ollama (par défaut : celui de l'API)")
    p.add_argument("--sortie", type=Path, default=SORTIE)
    p.add_argument("--remplacer", action="store_true", help="régénère aussi les réponses déjà validées")
    args = p.parse_args(argv)
    cle = os.getenv("API_KEY", "")

    try:
        sante = appeler(args.api, "/health", cle, delai=15)
        clients = appeler(args.api, "/clients", cle, delai=15)
    except (urllib.error.URLError, OSError) as e:
        print(f"L'API RAG ne répond pas sur {args.api} ({e}). Lance-la d'abord, ou donne la bonne adresse avec --api.")
        return 2
    if args.clients:
        voulus = {c.casefold() for c in args.clients}
        clients = [c for c in clients if c["name"].casefold() in voulus]
    print(f"API RAG : {args.api} · modèle {sante.get('llm_model')} · embeddings {sante.get('embed_model')} · "
          f"{len(clients)} client(s)")

    donnees = {"format": vc.FORMAT, "reponses": []}
    if args.sortie.exists():
        donnees = json.loads(args.sortie.read_text(encoding="utf-8"))

    for c in clients:
        existantes = [r for r in donnees["reponses"] if (r["route"], r["client_id"]) == (ROUTE, str(c["id"]))]
        if not args.remplacer and any(r["statut"] == "validee" for r in existantes):
            print(f"- {c['name']} : réponse déjà validée, gardée")
            continue
        demande = {"client": c["name"], **({"model": args.model} if args.model else {})}
        try:
            rep = appeler(args.api, ROUTE, cle, demande)
        except (urllib.error.URLError, OSError) as e:
            print(f"- {c['name']} : échec ({e}), rien n'est enregistré pour ce client")
            continue
        numero = max((int(r["id"].rsplit("-", 1)[1]) for r in existantes), default=0) + 1  # jamais réutilisé
        nouvelle = construire(rep, demande, sante.get("embed_model"), numero)
        if args.remplacer:
            for r in existantes:
                if r["statut"] == "validee":
                    r["statut"] = "rejetee"
                    r["commentaire"] = f"Remplacée par {nouvelle['id']} (--remplacer)"
        donnees["reponses"] = fusionner(donnees["reponses"], nouvelle)
        print(f"- {c['name']} : {nouvelle['source']}, {nouvelle['duree_s']} s, {len(nouvelle['extraits'])} extraits → {nouvelle['id']}")

    donnees["maj_le"] = maintenant()
    args.sortie.write_text(json.dumps(donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Écrit : {args.sortie}")
    erreurs = vc.verifier(donnees)
    for e in erreurs:
        print("  ERREUR", e)
    a_relire = sum(r["statut"] == "a_verifier" for r in donnees["reponses"])
    if a_relire:
        print(f"{a_relire} réponse(s) à relire : voir data/precalcul/README.md, étape « Relire ».")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
