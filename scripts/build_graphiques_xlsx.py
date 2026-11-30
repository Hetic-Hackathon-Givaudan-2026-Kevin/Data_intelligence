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
       ("PepsiCo", 41), ("Danone", 34), ("Nestlé", 33)], "bar", "Client", "Durée de génération (secondes)", g3_extra)
wb.save("docs/GRAPHIQUES_E2.xlsx")
