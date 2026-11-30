import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"
V, B, G = "#6542C2", "#2686C9", "#667085"
NOTE = "Données fictives, mesure du 12/11/2026, modèle qwen2.5:1.5b"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

def finish(fig, ax, title, xlabel, name, note=NOTE):
    ax.set_title(title, fontsize=13, fontweight="bold", loc="left")
    ax.set_xlabel(xlabel)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01, note, fontsize=8.5, color=G)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT / name, dpi=160); plt.close(fig)

# G1 – réussite par famille de tests (chiffres de docs/evaluation.md reportés tels quels)
fam = [("Génération", 5, 6), ("Nom du client", 12, 12), ("Recherche", 12, 12)]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.barh([f[0] for f in fam], [f[1] for f in fam], color=V)
for i, (_, ok, tot) in enumerate(fam): ax.text(ok + 0.2, i, f"{ok} sur {tot}", va="center")
ax.set_xlim(0, 14)
finish(fig, ax, "29 cas réussis sur 30", "Cas réussis", "G1_reussite_par_famille.png")

# G2 – avant/après schéma imposé
fig, ax = plt.subplots(figsize=(6.5, 4))
bars = ax.bar(["V1 (sans schéma)", "V2 (schéma imposé)"], [0, 5], color=[G, V], width=0.5)
for b, v in zip(bars, [0, 5]): ax.text(b.get_x() + b.get_width()/2, v + 0.1, f"{v} sur 6", ha="center")
ax.set_ylim(0, 7); ax.set_ylabel("Cas où le format est respecté")
ax.set_title("Sans notre correction, aucune réponse exploitable", fontsize=13, fontweight="bold", loc="left")
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(0.01, 0.01, NOTE, fontsize=8.5, color=G); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT / "G2_avant_apres_schema.png", dpi=160); plt.close(fig)

# KPI maquette – mêmes valeurs que docs/KPI_PILOTE_maquette.xlsx (FICTIF)
kp = [("Briefs complets au premier envoi (%)", 30, 80), ("Allers-retours (échanges par brief)", 3.3, 1.7),
      ("Délai de réponse (jours)", 9.1, 5.1), ("Brief → projet qualifié (%)", 40, 70)]
fig, axs = plt.subplots(1, 4, figsize=(14, 3.8))
for ax, (t, a, b) in zip(axs, kp):
    bs = ax.bar(["Sans\nl'outil", "Avec\nl'outil"], [a, b], color=[G, V], width=0.55)
    for x, v in zip(bs, [a, b]): ax.text(x.get_x() + x.get_width()/2, v, f"{v:g}", ha="center", va="bottom")
    ax.set_title(t, fontsize=10, fontweight="bold"); ax.set_ylim(0, max(a, b) * 1.25)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.suptitle("FICTIF – maquette du tableau de bord pilote (forme, pas un résultat)", color="#D94848", fontweight="bold", x=0.01, ha="left")
fig.text(0.01, 0.01, "Données fictives – maquette (20 briefs inventés)", fontsize=8.5, color=G)
fig.tight_layout(rect=(0, 0.04, 1, 0.92)); fig.savefig(OUT / "KPI_maquette_fictif.png", dpi=160); plt.close(fig)

# G3 – durée de génération par client (colonne « Durée » de docs/evaluation.md, « Détail : génération »)
dur = [("Maison Nova Drinks", 50), ("Nordic Food Industries", 34), ("Alimenta Distribution", 32),
       ("PepsiCo", 41), ("Danone", 34), ("Nestlé", 33)]
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh([d[0] for d in dur][::-1], [d[1] for d in dur][::-1], color=B)
for i, (_, v) in enumerate(dur[::-1]): ax.text(v + 0.7, i, f"{v} s", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.axvline(34, color=G, ls="--", lw=1); ax.text(34.5, 5.5, "médiane 34 s", color=G, fontsize=9)
ax.set_xlim(0, 60)
finish(fig, ax, "Environ 30 à 50 secondes :\non prépare la veille, pas en direct", "Durée de génération (secondes)", "G3_temps_par_client.png")
