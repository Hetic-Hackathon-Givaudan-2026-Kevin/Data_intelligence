"""E4 : lit docs/mesures/resultats.csv (VRAIES mesures) et dessine le graphique durée / cas réussis.
Colonnes : modele,passage,cas_reussis_sur_30,format_respecte_sur_6,duree_mediane_s"""
import csv, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent / "docs"
rows = list(csv.DictReader(open(root / "mesures" / "resultats.csv", encoding="utf-8")))
rows = [r for r in rows if r["cas_reussis_sur_30"].strip()]
if len(rows) < 6:
    sys.exit("Il faut 6 lignes remplies (2 modèles x 3 passages) avant de dessiner le graphique.")
fig, ax = plt.subplots(figsize=(7.5, 4.8))
colors = {}
for r in rows:
    c = colors.setdefault(r["modele"], ["#6542C2", "#2686C9", "#F4A340"][len(colors)])
    ax.scatter(float(r["duree_mediane_s"]), float(r["cas_reussis_sur_30"]), color=c, s=70, label=r["modele"] if r["passage"] == "1" else None)
    ax.annotate(f"P{r['passage']}", (float(r["duree_mediane_s"]), float(r["cas_reussis_sur_30"])), textcoords="offset points", xytext=(6, 4), fontsize=9)
ax.set_xlabel("Durée médiane (secondes)"); ax.set_ylabel("Cas réussis sur 30"); ax.set_ylim(0, 31)
ax.set_title("Le meilleur modèle est en haut à gauche (rapide et juste)", loc="left", fontsize=12, fontweight="bold")
ax.legend(); [ax.spines[s].set_visible(False) for s in ("top", "right")]
fig.text(0.01, 0.01, "Données fictives, mesures réelles de l'équipe (3 passages par modèle)", fontsize=8.5, color="#667085")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(root / "figures" / "E4_benchmark_modeles.png", dpi=160)
print("Graphique écrit : docs/figures/E4_benchmark_modeles.png")
