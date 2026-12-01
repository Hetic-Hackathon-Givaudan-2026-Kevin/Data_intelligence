from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList

F = "Arial"; hdr = PatternFill("solid", fgColor="E6E9EF")
thin = Side(style="thin", color="BBBBBB"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
NOTE = "Données fictives, mesure du 12/11/2026, modèle qwen2.5:1.5b"
SRC = "Source : docs/evaluation.md (chiffres recopiés sans modification)."

def sheet(wb, name, title, heads, rows, bar_type, xlabel, ylabel, extra=None, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws["A1"] = title; ws["A1"].font = Font(name=F, bold=True, size=13)
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=3, column=i, value=h); c.font = Font(name=F, bold=True); c.fill = hdr; c.border = box
    for r, row in enumerate(rows, 4):
        for i, v in enumerate(row, 1):
            c = ws.cell(row=r, column=i, value=v); c.border = box
            c.font = Font(name=F, color="0000FF" if i > 1 else "000000")
    last = 3 + len(rows)
    if extra: extra(ws, last)
    ws.column_dimensions["A"].width = 30; ws.column_dimensions["B"].width = 18
    ch = BarChart(); ch.type = bar_type; ch.title = title; ch.legend = None; ch.height = 8; ch.width = 18
    ch.add_data(Reference(ws, min_col=2, min_row=3, max_row=last), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=4, max_row=last))
    ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True
    ch.x_axis.title = xlabel; ch.y_axis.title = ylabel
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.column_dimensions["C"].width = 14; ws.add_chart(ch, "E3")
    n = last + 6
    ws.cell(row=n, column=1, value=NOTE).font = Font(name=F, italic=True, size=9)
    ws.cell(row=n + 1, column=1, value=SRC).font = Font(name=F, italic=True, size=9)
    ws.cell(row=n + 2, column=1, value="Légende : texte bleu = valeurs saisies ; noir = formule.").font = Font(name=F, italic=True, size=9)
    return ws

wb = Workbook()
def g1_extra(ws, last):
    ws.cell(row=last + 1, column=1, value="Total").font = Font(name=F, bold=True)
    ws.cell(row=last + 1, column=2, value=f"=SUM(B4:B{last})").font = Font(name=F, bold=True)
    ws.cell(row=last + 1, column=3, value="sur 30 cas").font = Font(name=F)
sheet(wb, "G1", "29 cas réussis sur 30", ["Famille de tests", "Cas réussis"],
      [("Recherche (sur 12)", 12), ("Nom du client (sur 12)", 12), ("Génération (sur 6)", 5)],
      "bar", "Famille de tests", "Cas réussis", g1_extra, first=True)
sheet(wb, "G2", "Sans notre correction, aucune réponse exploitable", ["Version", "Format respecté (sur 6)"],
      [("V1 (sans schéma imposé)", 0), ("V2 (schéma imposé)", 5)], "col", "Version", "Cas où le format est respecté")
def g3_extra(ws, last):
    ws.cell(row=last + 1, column=1, value="Médiane").font = Font(name=F, bold=True)
    ws.cell(row=last + 1, column=2, value=f"=MEDIAN(B4:B{last})").font = Font(name=F, bold=True)
sheet(wb, "G3", "Environ 30 à 50 secondes : on prépare la veille, pas en direct", ["Client", "Durée (secondes)"],
      [("Maison Nova Drinks", 50), ("Nordic Food Industries", 34), ("Alimenta Distribution", 32),
       ("Client A (fictif)", 41), ("Client B (fictif)", 34), ("Client C (fictif)", 33)], "bar", "Client", "Durée de génération (secondes)", g3_extra)

# G4 / G5 : qualité de la détection (évaluation Data, jeu fictif de 24 clients)
def detection(wb):
    ws = wb.create_sheet("G4")
    ws["A1"] = "72 % des propositions sont justes, mais une opportunité sur deux est manquée"; ws["A1"].font = Font(name=F, bold=True, size=13)
    for i, h in enumerate(["Spécialité", "Précision (%)", "Rappel (%)", "F1"], 1):
        c = ws.cell(row=3, column=i, value=h); c.font = Font(name=F, bold=True); c.fill = hdr; c.border = box
    for r, row in enumerate([("Boissons", 67, 44, 0.53), ("Produits laitiers", 83, 56, 0.67), ("Plats préparés et sauces", 67, 44, 0.53), ("Hygiène et soins", 71, 56, 0.62), ("Total", 72, 50, 0.59)], 4):
        for i, v in enumerate(row, 1):
            c = ws.cell(row=r, column=i, value=v); c.border = box; c.font = Font(name=F, color="0000FF" if i > 1 else "000000")
    ws.column_dimensions["A"].width = 28
    ch = BarChart(); ch.type = "col"; ch.title = "Précision et rappel par spécialité"; ch.height = 8; ch.width = 18
    ch.add_data(Reference(ws, min_col=2, max_col=3, min_row=3, max_row=8), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=4, max_row=8)); ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True
    ch.y_axis.title = "Pourcentage"; ch.x_axis.delete = False; ch.y_axis.delete = False; ws.add_chart(ch, "F3")
    for n, t in enumerate(["Jeu fictif de 24 clients, 36 opportunités attendues et 18 pièges.", "Source : évaluation de la détection (data/eval_detection/evaluer_detection.py), chiffres recopiés sans modification.", "Légende : texte bleu = valeurs saisies ; noir = formule."]):
        ws.cell(row=11 + n, column=1, value=t).font = Font(name=F, italic=True, size=9)
    w5 = wb.create_sheet("G5")
    w5["A1"] = "Tout ce qui est explicite est trouvé, presque rien de ce qui est reformulé"; w5["A1"].font = Font(name=F, bold=True, size=13)
    for i, h in enumerate(["Type de cas", "Nature", "Réussis", "Total", "Taux (%)"], 1):
        c = w5.cell(row=3, column=i, value=h); c.font = Font(name=F, bold=True); c.fill = hdr; c.border = box
    cas = [("Explicite", "vraie opportunité", 14, 14), ("Double signal", "vraie opportunité", 3, 6), ("Paraphrase", "vraie opportunité", 1, 9),
           ("Vocabulaire métier", "vraie opportunité", 0, 6), ("Marque de distributeur", "vraie opportunité", 0, 1),
           ("Hypothèse", "piège", 4, 4), ("Signal de marché seul", "piège", 4, 4), ("Suivi de projet", "piège", 2, 2),
           ("Projet déjà engagé", "piège", 1, 4), ("Négation", "piège", 0, 4)]
    for r, row in enumerate(cas, 4):
        for i, v in enumerate(row, 1):
            c = w5.cell(row=r, column=i, value=v); c.border = box; c.font = Font(name=F, color="0000FF" if i in (3, 4) else "000000")
        c = w5.cell(row=r, column=5, value=f"=C{r}/D{r}*100"); c.border = box; c.font = Font(name=F); c.number_format = "0"
    w5.column_dimensions["A"].width = 26; w5.column_dimensions["B"].width = 18
    ch = BarChart(); ch.type = "bar"; ch.title = "Taux de réussite par type de cas (%)"; ch.legend = None; ch.height = 9; ch.width = 18
    ch.add_data(Reference(w5, min_col=5, min_row=3, max_row=13), titles_from_data=True)
    ch.set_categories(Reference(w5, min_col=1, min_row=4, max_row=13)); ch.dataLabels = DataLabelList(); ch.dataLabels.showVal = True
    ch.y_axis.title = "Cas réussis (%)"; ch.x_axis.delete = False; ch.y_axis.delete = False; w5.add_chart(ch, "G3")
    for n, t in enumerate(["Jeu fictif de 24 clients, 36 opportunités attendues et 18 pièges.", "Source : évaluation de la détection (data/eval_detection/evaluer_detection.py), chiffres recopiés sans modification.", "Légende : texte bleu = valeurs saisies ; noir = formule."]):
        w5.cell(row=16 + n, column=1, value=t).font = Font(name=F, italic=True, size=9)
detection(wb)
wb.save("docs/GRAPHIQUES_E2.xlsx")
