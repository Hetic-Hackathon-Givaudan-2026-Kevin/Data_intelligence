"""E4 : lit docs/mesures/<modele>_<n>/evaluation.md (sortie de evaluer.py) et remplit docs/mesures/resultats.csv.
Aucune valeur n'est inventée : un chiffre introuvable reste vide et est signalé."""
import csv, re, sys
from pathlib import Path

MES = Path(__file__).resolve().parent.parent / "docs" / "mesures"
rows, problems = [], []
for d in sorted(p for p in MES.iterdir() if p.is_dir()):
    f = d / "evaluation.md"
    if not f.exists():
        problems.append(f"{d.name} : evaluation.md absent"); continue
    t = f.read_text(encoding="utf-8")
    model = re.search(r"Modèle de génération : `([^`]+)`", t)
    ok = re.search(r"\*\*(\d+)/30 cas réussis", t)
    v2 = re.search(r"^\|\s*V2\s*\|.*?\|\s*(\d+)/6\s*\|\s*(\d+)\s*s\s*\|", t, re.M)
    m = re.match(r"(?:qwen|gemma)_(\d+)$", d.name)
    if not (model and ok and v2 and m):
        problems.append(f"{d.name} : chiffre introuvable (modèle={bool(model)}, cas={bool(ok)}, V2={bool(v2)}, nom_dossier={bool(m)})"); continue
    rows.append([model.group(1), int(m.group(1)), int(ok.group(1)), int(v2.group(1)), int(v2.group(2))])
mesures = {(r[0], r[1]): r for r in rows}
attendu = [(m, n) for m in ("qwen2.5:1.5b", "gemma2:2b") for n in (1, 2, 3)]
with open(MES / "resultats.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["modele", "passage", "cas_reussis_sur_30", "format_respecte_sur_6", "duree_mediane_s"])
    for k in attendu: w.writerow(mesures.get(k, [k[0], k[1], "", "", ""]))  # les passages non mesurés restent vides
manquants = [k for k in attendu if k not in mesures]
if manquants: print("Passages pas encore mesurés :", ", ".join(f"{m} n°{n}" for m, n in manquants))
print("Lignes écrites :", len(rows))
for r in rows: print(" ", r)
for p in problems: print("ATTENTION :", p)
if len(rows) < 6: print("Il faut 6 passages (3 par modèle) pour le graphique.")
sys.exit(1 if problems else 0)
