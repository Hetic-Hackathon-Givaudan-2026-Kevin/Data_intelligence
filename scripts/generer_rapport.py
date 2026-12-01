"""Génère docs/RAPPORT_EVRAD_G03.pdf : compte rendu de la mission Evrad (E1 à E5).
Usage : python scripts/generer_rapport.py [--e1] [--ngrok-envoye]
  --e1            : l'API RAG tourne sur mon poste (E1 réussie)
  --ngrok-envoye  : l'adresse ngrok a été envoyée à Kevin
Le tableau E4 est lu dans docs/mesures/resultats.csv : tant qu'il est vide, le rapport écrit « à mesurer »."""
import csv, sys, datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"; FIG = DOCS / "figures"
FONT, BOLD = "Helvetica", "Helvetica-Bold"
for reg, bold in [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                  ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf")]:
    if Path(reg).exists() and Path(bold).exists():
        pdfmetrics.registerFont(TTFont("Corps", reg)); pdfmetrics.registerFont(TTFont("CorpsB", bold))
        FONT, BOLD = "Corps", "CorpsB"; break

V = colors.HexColor("#6542C2"); G = colors.HexColor("#667085"); L = colors.HexColor("#F2F0FA")
st = getSampleStyleSheet()
P = ParagraphStyle("p", parent=st["Normal"], fontName=FONT, fontSize=9.5, leading=13.5)
Sm = ParagraphStyle("s", parent=P, fontSize=8, textColor=G, leading=11)
H1 = ParagraphStyle("h1", parent=P, fontName=BOLD, fontSize=15, textColor=V, spaceBefore=10, spaceAfter=6, leading=19)
H2 = ParagraphStyle("h2", parent=P, fontName=BOLD, fontSize=11, spaceBefore=8, spaceAfter=3)
T = ParagraphStyle("t", parent=P, fontName=BOLD, fontSize=21, leading=26, textColor=V)
Cell = ParagraphStyle("c", parent=P, fontSize=8.5, leading=11)
CellB = ParagraphStyle("cb", parent=Cell, fontName=BOLD)

def table(data, widths, head=True):
    rows = [[Paragraph(str(c), CellB if (head and i == 0) else Cell) for c in r] for i, r in enumerate(data)]
    t = Table(rows, colWidths=[w * cm for w in widths], repeatRows=1 if head else 0)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D5DD")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BACKGROUND", (0, 0), (-1, 0), L if head else colors.white), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t

def img(name, w=15):
    p = FIG / name
    if not p.exists(): return Paragraph(f"(image absente : {name})", Sm)
    from PIL import Image as PI
    iw, ih = PI.open(p).size
    return Image(str(p), width=w * cm, height=w * cm * ih / iw)

e1 = "--e1" in sys.argv; envoye = "--ngrok-envoye" in sys.argv
mes = []
csvp = DOCS / "mesures" / "resultats.csv"
if csvp.exists():
    mes = [r for r in csv.DictReader(open(csvp, encoding="utf-8")) if (r.get("cas_reussis_sur_30") or "").strip()]
e4_ok = len(mes) >= 6
today = datetime.date.today().strftime("%d/%m/%Y")

def statut(ok, partiel=False):
    return "Fait" if ok else ("Partiel" if partiel else "À faire sur mon poste")

s = []
s += [Paragraph("Compte rendu de mission : partie Evrad", T), Spacer(1, 4),
      Paragraph("Projet Givaudan Opportunity Radar, équipe G03, Data, semaine 2. Données fictives.", P),
      Paragraph(f"Auteur : Evrad Marold Okoue Nfane. Date du rapport : {today}. Branche Git : data/evrad-semaine2.", Sm), Spacer(1, 8),
      Paragraph("Objectif : mesurer et montrer", H1),
      Paragraph("Montrer en 10 secondes, par des graphiques et des KPI, ce que vaut l'IA locale qui propose 3 questions à partir du nom d'un client (API RAG, modèle qwen2.5:1.5b via Ollama).", P),
      Paragraph("État des missions", H1)]
s.append(table([
    ["Mission", "Livrable attendu", "État", "Preuve"],
    ["E1. Relancer l'API RAG", "Adresse ngrok envoyée à Kevin", statut(e1 and envoye, e1), "/health affiche client_chunks = 36 (à vérifier sur mon poste)"],
    ["E2. Graphiques existants", "3 graphiques PNG", "Fait", "docs/figures/G1, G2, G3 ; docs/GRAPHIQUES_E2.xlsx"],
    ["E3. KPI du pilote", "Tableau des 4 KPI + maquette", "Fait", "docs/KPI_PILOTE.md ; docs/KPI_PILOTE_maquette.xlsx"],
    ["E4. Comparer les modèles", "Tableau de mesures + benchmark_llm.pdf", statut(e4_ok, False), "docs/mesures/ ; docs/benchmark_llm.md"],
    ["E5. Tableau de bord final", "Une page qui rassemble tout", "Fait, sauf le graphique E4" if not e4_ok else "Fait", "docs/TABLEAU_DE_BORD.md"],
], [3.3, 4.2, 3.2, 6.3]))
s += [Spacer(1, 4), Paragraph("Règle appliquée : un chiffre écrit dans un document vient d'un fichier ou d'une mesure. Ce qui n'est pas encore mesuré est écrit « à mesurer ».", Sm), PageBreak()]

s += [Paragraph("E2. Graphiques des résultats existants", H1),
      Paragraph("Les chiffres sont recopiés sans modification depuis docs/evaluation.md (mesure du 12/11/2026, modèle qwen2.5:1.5b). Chaque graphique a pour titre la phrase du message, l'unité sur l'axe et la mention « Données fictives ».", P), Spacer(1, 4),
      table([["Graphique", "Données", "Message"],
             ["G1. Réussite par famille de tests", "Recherche 12/12 ; Nom du client 12/12 ; Génération 5/6", "29 cas réussis sur 30"],
             ["G2. Avant et après le schéma imposé", "V1 : 0/6 ; V2 : 5/6", "Sans notre correction, aucune réponse exploitable"],
             ["G3. Temps par client", "50, 34, 32, 41, 34, 33 secondes", "Environ 30 à 50 secondes : on prépare la veille, pas en direct"]], [5, 6, 6]),
      Spacer(1, 6), img("G1_reussite_par_famille.png", 12), Spacer(1, 4), img("G2_avant_apres_schema.png", 9), PageBreak(),
      img("G3_temps_par_client.png", 12), Spacer(1, 10)]

s += [Paragraph("E3. KPI du pilote (3 mois)", H1),
      Paragraph("<b>DONNÉES FICTIVES – maquette.</b> Les chiffres ci-dessous montrent la forme du tableau de bord, jamais un résultat. Ils viennent de 20 briefs inventés (10 « sans l'outil », 10 « avec l'outil ») dans docs/KPI_PILOTE_maquette.xlsx, calculés par formules.", P), Spacer(1, 4),
      table([["KPI", "Formule", "Unité", "Source demain", "Fréquence", "Objectif", "Sans l'outil (fictif)", "Avec l'outil (fictif)"],
             ["Briefs complets au premier envoi", "Briefs sans information manquante ÷ briefs envoyés × 100", "%", "Pegasus", "Chaque semaine", "à fixer par le Product", "30", "80"],
             ["Allers-retours", "Échanges commercial ↔ créatifs ÷ nombre de briefs", "échanges par brief", "Pegasus", "Chaque semaine", "à fixer par le Product", "3,3", "1,7"],
             ["Délai de réponse aux briefs", "Moyenne de (date de réponse − date d'envoi)", "jours", "Pegasus", "Chaque semaine", "à fixer par le Product", "9,1", "5,1"],
             ["Brief → projet qualifié", "Briefs devenus projets qualifiés ÷ briefs envoyés × 100", "%", "Salesforce", "Chaque mois", "à fixer par le Product", "40", "70"]],
            [2.5, 3.0, 1.6, 2.0, 2.1, 1.9, 1.9, 1.9]),
      Spacer(1, 6), img("KPI_maquette_fictif.png", 17), PageBreak()]

s += [Paragraph("E4. Comparaison des modèles d'IA", H1),
      Paragraph("Question du jury : « Avez-vous essayé un autre modèle ? ». Méthode : 3 passages de evaluer.py pour qwen2.5:1.5b et 3 pour gemma2:2b, Ollama ouvert, ordinateur au repos.", P), Spacer(1, 4)]
par = {(r["modele"], r["passage"]): r for r in mes}
lignes = []
for m in ("qwen2.5:1.5b", "gemma2:2b"):
    for n in ("1", "2", "3"):
        r = par.get((m, n))
        lignes.append([m, n] + ([r["cas_reussis_sur_30"], r["format_respecte_sur_6"], r["duree_mediane_s"]] if r else ["à mesurer"] * 3))
s.append(table([["Modèle", "Passage", "Cas réussis sur 30", "Format respecté (V2) sur 6", "Durée médiane (s)"]] + lignes, [4, 2.5, 3.5, 4.5, 3]))
if e4_ok:
    s += [Spacer(1, 6), img("E4_benchmark_modeles.png", 13)]
else:
    s.append(Paragraph(f"{len(mes)} passage(s) sur 6 mesuré(s). Le passage qwen2.5:1.5b n°1 reprend l'évaluation du 12/11/2026 (docs/mesures/qwen_1/evaluation.md). Les autres se mesurent sur mon poste (Ollama et le dépôt Gr03-Marvels-MD4 sont nécessaires), puis : python scripts/releve_mesures.py, python scripts/benchmark_graphe.py, et relancer ce rapport.", Sm))

s += [PageBreak(), Paragraph("Qualité de la détection des opportunités", H1),
      Paragraph("Mesures réelles faites sur un jeu <b>fictif</b> de 24 clients (36 opportunités attendues, 18 pièges) par data/eval_detection/evaluer_detection.py. Ce ne sont pas les 4 KPI du pilote, qui restent une maquette fictive.", P), Spacer(1, 4),
      table([["Indicateur", "Valeur", "Sens"],
             ["Précision", "72 %", "Part des propositions qui sont justes (18 sur 25)"],
             ["Rappel", "50 %", "Part des vraies opportunités trouvées (18 sur 36)"],
             ["F1", "0,59", "Résume précision et rappel, entre 0 et 1"],
             ["Pièges évités", "11/18", "Cas où le moteur ne propose rien, à raison"],
             ["Statut juste", "18/18", "Sur les opportunités justes"],
             ["Clients qui font planter le moteur", "0", "Contre 3 avant la correction"]], [5.5, 2.5, 9]),
      Spacer(1, 6), img("G4_detection_par_specialite.png", 13), Spacer(1, 4), img("G5_detection_par_type_de_cas.png", 13),
      Paragraph("Points forts : les besoins explicites sont trouvés à chaque fois (14/14) et les hypothèses ou signaux de marché seuls ne piègent pas le moteur. Points faibles : reformulations et vocabulaire métier (1 cas sur 15), négations (0/4).", P), PageBreak()]

s += [Paragraph("E5. Tableau de bord final", H1),
      Paragraph("docs/TABLEAU_DE_BORD.md rassemble, dans l'ordre : G1, G2, le graphique E4, les KPI de E3 (puis G3 en complément), avec une phrase sous chaque image et 3 lignes de limites. Critère de fin : le fichier s'affiche sur GitHub avec toutes les images.", P),
      Paragraph("Travail avec Git", H1),
      table([["Étape", "Détail"],
             ["Branche", "data/evrad-semaine2 (jamais directement main)"],
             ["Fichiers publiés", "docs/ et scripts/ uniquement, ajoutés un par un ; jamais .env, .venv, chroma_db, clé d'API ou token ngrok"],
             ["Fusion", "Pull request vers main, relue par Ossama avant « Merge », prévue le 27/11"]], [4, 13]),
      Paragraph("Limites", H1),
      Paragraph("• Données fictives : les chiffres des KPI montrent la forme du tableau de bord, pas un résultat.<br/>• Petit nombre de cas (30) ; une seule mesure documentée pour le modèle de référence à ce jour.<br/>• Les questions de l'IA ne sont pas encore relues par un commercial senior ; environ la moitié sont utilisables telles quelles d'après la fiche de travail d'Amir.<br/>• PepsiCo, Danone et Nestlé sont des marques réelles : les contenus sont inventés.", P)]

def foot(c, d):
    c.saveState(); c.setFont(FONT, 7.5); c.setFillColor(G)
    c.drawString(2 * cm, 1.2 * cm, "Missions Data – semaine 2 – Projet Givaudan (G03) – Evrad – données fictives")
    c.drawRightString(19 * cm, 1.2 * cm, f"Page {d.page}"); c.restoreState()

out = DOCS / "RAPPORT_EVRAD_G03.pdf"
SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
                  title="Compte rendu Evrad – G03", author="Evrad Marold Okoue Nfane").build(s, onFirstPage=foot, onLaterPages=foot)
print("Rapport écrit :", out)
