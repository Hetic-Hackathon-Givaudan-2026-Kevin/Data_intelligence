from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList

F = "Arial"
rows = [  # (envoi, réponse, complet, allers-retours, projet, groupe)
 ((2026,9,2),(2026,9,12),"non",4,"non"),((2026,9,4),(2026,9,11),"oui",2,"oui"),((2026,9,8),(2026,9,19),"non",5,"non"),
 ((2026,9,10),(2026,9,18),"non",3,"oui"),((2026,9,15),(2026,9,24),"oui",2,"non"),((2026,9,17),(2026,9,29),"non",4,"non"),
 ((2026,9,22),(2026,10,1),"non",3,"oui"),((2026,9,24),(2026,10,2),"oui",2,"non"),((2026,9,29),(2026,10,9),"non",5,"non"),
 ((2026,10,1),(2026,10,8),"non",3,"oui"),
 ((2026,10,5),(2026,10,9),"oui",1,"oui"),((2026,10,6),(2026,10,12),"oui",2,"oui"),((2026,10,8),(2026,10,13),"non",2,"non"),
 ((2026,10,12),(2026,10,16),"oui",1,"oui"),((2026,10,14),(2026,10,20),"oui",2,"non"),((2026,10,15),(2026,10,19),"oui",1,"oui"),
 ((2026,10,19),(2026,10,26),"non",3,"oui"),((2026,10,21),(2026,10,26),"oui",2,"oui"),((2026,10,26),(2026,10,30),"oui",1,"non"),
 ((2026,10,28),(2026,11,3),"oui",2,"oui")]
wb = Workbook()
ws = wb.active; ws.title = "Briefs fictifs"
hdr = PatternFill("solid", fgColor="E6E9EF"); warn = PatternFill("solid", fgColor="FFF2CC")
thin = Side(style="thin", color="BBBBBB"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
ws["A1"] = "DONNÉES FICTIVES – maquette"; ws["A1"].font = Font(name=F, bold=True, size=14, color="D94848")
ws["A2"] = "Valeurs inventées pour montrer la forme du tableau de bord, jamais un résultat. Colonne H = calcul automatique (réponse − envoi)."
ws["A2"].font = Font(name=F, italic=True, size=10)
heads = ["Identifiant","Date d'envoi","Date de réponse","Complet (oui/non)","Nombre d'allers-retours","Devenu projet (oui/non)","Avec ou sans l'outil","Délai (jours)"]
for i,h in enumerate(heads,1):
    c = ws.cell(row=4,column=i,value=h); c.font=Font(name=F,bold=True); c.fill=hdr; c.border=box; c.alignment=Alignment(wrap_text=True,vertical="center")
for n,(e,r,comp,ar,proj) in enumerate(rows):
    rr = 5+n
    vals = [f"BRF-FICTIF-{n+1:02d}", date(*e), date(*r), comp, ar, proj, "sans l'outil" if n<10 else "avec l'outil", f"=C{rr}-B{rr}"]
    for i,v in enumerate(vals,1):
        c = ws.cell(row=rr,column=i,value=v); c.font=Font(name=F,color="0000FF" if i<8 else "000000"); c.border=box
        if i in (2,3): c.number_format="dd/mm/yyyy"
ws["A26"] = "Légende : texte bleu = valeurs saisies (fictives) ; noir = formule. Hypothèse : 10 briefs sans l'outil (sept.–oct. 2026), 10 avec l'outil (oct.–nov. 2026), valeurs inventées."
ws["A26"].font = Font(name=F, italic=True, size=9)
for col,w in zip("ABCDEFGH",[18,14,16,16,18,18,18,12]): ws.column_dimensions[col].width = w
ws.row_dimensions[4].height = 32; ws.freeze_panes = "A5"

k = wb.create_sheet("KPI")
k["A1"] = "DONNÉES FICTIVES – maquette"; k["A1"].font = Font(name=F,bold=True,size=14,color="D94848")
k["A2"] = "Les chiffres des colonnes G et H sont fictifs : ils montrent la forme du tableau de bord, pas une mesure."; k["A2"].font=Font(name=F,italic=True,size=10)
kh = ["KPI","Formule","Unité","Où trouver la donnée, demain","Fréquence","Objectif (à fixer par le Product)","Sans l'outil (fictif)","Avec l'outil (fictif)"]
for i,h in enumerate(kh,1):
    c = k.cell(row=3,column=i,value=h); c.font=Font(name=F,bold=True); c.fill=hdr; c.border=box; c.alignment=Alignment(wrap_text=True,vertical="center")
B = "'Briefs fictifs'!"
rg = lambda col: f"{B}${col}$5:${col}$24"
def f(kind, grp):
    g = f"$B$9" if grp=="sans" else "$C$9"
    if kind=="complet": return f"=COUNTIFS({rg('G')},{g},{rg('D')},\"oui\")/COUNTIFS({rg('G')},{g})*100"
    if kind=="ar":      return f"=AVERAGEIFS({rg('E')},{rg('G')},{g})"
    if kind=="delai":   return f"=AVERAGEIFS({rg('H')},{rg('G')},{g})"
    return f"=COUNTIFS({rg('G')},{g},{rg('F')},\"oui\")/COUNTIFS({rg('G')},{g})*100"
kpis = [("Briefs complets au premier envoi","Briefs sans information manquante ÷ briefs envoyés × 100","%","Pegasus","Chaque semaine","complet","0.0"),
        ("Allers-retours","Nombre d'échanges commercial ↔ créatifs ÷ nombre de briefs","échanges par brief","Pegasus","Chaque semaine","ar","0.0"),
        ("Délai de réponse aux briefs","Moyenne de (date de réponse − date d'envoi)","jours","Pegasus","Chaque semaine","delai","0.0"),
        ("Brief → projet qualifié","Briefs devenus projets qualifiés ÷ briefs envoyés × 100","%","Salesforce","Chaque mois","projet","0.0")]
for n,(a,b,c_,d,e,kind,fmt) in enumerate(kpis):
    r = 4+n
    for i,v in enumerate([a,b,c_,d,e,None,f(kind,"sans"),f(kind,"avec")],1):
        c = k.cell(row=r,column=i,value=v); c.font=Font(name=F); c.border=box; c.alignment=Alignment(wrap_text=True,vertical="top")
        if i>=7: c.number_format=fmt
    k.cell(row=r,column=6).fill = warn
k["A9"] = "Étiquettes utilisées par les formules"; k["B9"]="sans l'outil"; k["C9"]="avec l'outil"
for c in ("A9","B9","C9"): k[c].font=Font(name=F,size=10,color="0000FF" if c!="A9" else "000000")
k["A10"] = "Objectif : laissé vide volontairement, c'est au Product de le fixer."; k["A10"].font=Font(name=F,italic=True,size=9)
for col,w in zip("ABCDEFGH",[30,42,18,22,16,22,16,16]): k.column_dimensions[col].width = w
k.row_dimensions[3].height = 32
for n,(a,*_) in enumerate(kpis):
    ch = BarChart(); ch.type="col"; ch.title=f"{a} (FICTIF)"; ch.legend=None; ch.height=7; ch.width=11
    ch.add_data(Reference(k,min_col=7,max_col=8,min_row=4+n),from_rows=True,titles_from_data=False)
    ch.set_categories(Reference(k,min_col=7,max_col=8,min_row=3))
    ch.dataLabels = DataLabelList(); ch.dataLabels.showVal=True
    ch.y_axis.title = kpis[n][2]; ch.y_axis.delete=False; ch.x_axis.delete=False
    k.add_chart(ch, f"{'A' if n%2==0 else 'E'}{12+(n//2)*16}")
wb.save("docs/KPI_PILOTE_maquette.xlsx")
