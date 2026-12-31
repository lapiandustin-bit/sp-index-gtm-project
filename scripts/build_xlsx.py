import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

rows=list(csv.DictReader(open("prospect_list.csv")))
SEA={"EIDO","IDX","ASEA","EWM","THD","EPHE","VNM","EWS"}
F="Arial"; H=Font(name=F,bold=True,color="FFFFFF"); HF=PatternFill("solid",fgColor="B91C1C")
BLUE=Font(name=F,color="0000FF"); BLK=Font(name=F); BOLD=Font(name=F,bold=True); YEL=PatternFill("solid",fgColor="FFFF00")
GRN=Font(name=F,color="008000"); thin=Side(style="thin",color="D0D0D0")
def hdr(ws,r,vals):
    for i,v in enumerate(vals,1):
        c=ws.cell(r,i,v); c.font=H; c.fill=HF; c.alignment=Alignment(wrap_text=True,vertical="center")
def widths(ws,w):
    for i,x in enumerate(w,1): ws.column_dimensions[get_column_letter(i)].width=x

wb=Workbook()
# ---------------- Notes
n=wb.active; n.title="Notes"
notes=[("Go-to-Market Plan for an S&P Indonesia / ASEAN Index — student portfolio project",True),
("Not affiliated with S&P Dow Jones Indices. A practice exercise built from public data.",False),
("",False),
("Data: fund name, issuer, AUM, expense ratio and index tracked from stockanalysis.com ETF pages, checked 2026-12-31 (links on Prospects tab).",False),
("Blue text = inputs or assumptions you can change. Black = formulas. Green = links to another tab. Yellow fill = key assumptions.",False),
("Scoring (Prospects tab): Size 0–3 by AUM tier + Competitor 0–2 (uses MSCI/FTSE/MarketVector = 2) + Fit 0–2 (Indonesia/SE Asia = 2, broad Asia/EM = 1). Max 7.",False),
("Licensing fee in Pricing tab: 2.0 bps base case, anchored to S&P Global FY2025 10-K (2.53 bps blended upper bound); capped at 1/3 of fund expense ratio (assumption). Win probabilities: quant_analysis.md.",False),
("Campaign Tracker shows a PLANNED outreach sequence. No outreach has happened; stages are targets for an 8-week campaign.",False),
("Tabs: Prospects → Issuer Summary → Campaign Tracker → Pricing.",False)]
for i,(t,b) in enumerate(notes,1): n.cell(i,1,t).font=Font(name=F,bold=b,size=12 if b else 10)
n.column_dimensions["A"].width=130

# ---------------- Assumptions on Prospects top
p=wb.create_sheet("Prospects")
p["A1"]="Size tiers (AUM $M):"; p["A1"].font=BOLD
for col,(lab,val) in zip("BCD",[("Tier 3 ≥",10000),("Tier 2 ≥",1000),("Tier 1 ≥",100)]):
    pass
p["B1"]="≥ for 3 pts"; p["C1"]=10000; p["D1"]="≥ for 2 pts"; p["E1"]=1000; p["F1"]="≥ for 1 pt"; p["G1"]=100
for c in ("C1","E1","G1"): p[c].font=BLUE; p[c].number_format="#,##0"
for c in ("B1","D1","F1"): p[c].font=BLK
cols=["Ticker","Fund name","Issuer","AUM ($M)","Expense ratio","Index tracked","Index provider","Region focus","Size score","Competitor score","Fit score","Total score","Rank","Source link","Date checked","Sort key","SE Asia rank"]
hdr(p,3,cols)
for i,r in enumerate(rows,4):
    reg="Indonesia / SE Asia" if r["Ticker"] in SEA else "Broad Asia / EM"
    vals=[r["Ticker"],r["Fund name"],r["Issuer"],float(r["AUM ($M)"]),float(r["Expense ratio (%)"])/100,r["Index tracked"],r["Index provider"],reg]
    for j,v in enumerate(vals,1):
        c=p.cell(i,j,v); c.font=BLUE if j in (4,5,7,8) else BLK
    p.cell(i,4).number_format="#,##0.0"; p.cell(i,5).number_format="0.00%"
    p.cell(i,9,f'=IF(D{i}>=$C$1,3,IF(D{i}>=$E$1,2,IF(D{i}>=$G$1,1,0)))')
    p.cell(i,10,f'=IF(OR(G{i}="MSCI",G{i}="FTSE Russell",G{i}="MarketVector"),2,0)')
    p.cell(i,11,f'=IF(H{i}="Indonesia / SE Asia",2,1)')
    p.cell(i,12,f'=I{i}+J{i}+K{i}')
    p.cell(i,16,f'=L{i}+D{i}/10000000')
    p.cell(i,13,f'=RANK(P{i},$P$4:$P${3+len(rows)})')
    p.cell(i,17,f'=IF(H{i}="Indonesia / SE Asia",COUNTIFS($H$4:$H${3+len(rows)},"Indonesia / SE Asia",$P$4:$P${3+len(rows)},">"&P{i})+1,"")')
    for j in range(9,14): p.cell(i,j).font=BLK
    p.cell(i,14,r["Source link"]).font=BLK; p.cell(i,15,r["Date checked"]).font=BLK
last=3+len(rows)
p.cell(last+1,3,"Total").font=BOLD; p.cell(last+1,4,f"=SUM(D4:D{last})").font=BOLD; p.cell(last+1,4).number_format="#,##0.0"
p.cell(4,4).comment=Comment("Source: stockanalysis.com ETF page for each ticker, checked 2026-12-31 (see column N).","Dustin")
p.cell(3,13).comment=Comment("Ties broken by fund size via Sort key (col P = score + AUM/10M). Rank 1 = call first.","Dustin")
widths(p,[8,44,18,11,10,40,15,18,8,11,8,9,7,36,12,10,12]); p.freeze_panes="B4"

# ---------------- Issuer summary
s=wb.create_sheet("Issuer Summary")
s["A1"]="Assets by index provider (this 20-fund group)"; s["A1"].font=Font(name=F,bold=True,size=12)
hdr(s,2,["Index provider","# ETFs","AUM ($M)","Share of AUM"])
provs=["MSCI","FTSE Russell","S&P DJI","MarketVector","WisdomTree (self-indexed)"]
for i,pv in enumerate(provs,3):
    s.cell(i,1,pv).font=BLK
    s.cell(i,2,f'=COUNTIF(Prospects!$G$4:$G${last},A{i})').font=GRN
    s.cell(i,3,f'=SUMIF(Prospects!$G$4:$G${last},A{i},Prospects!$D$4:$D${last})').font=GRN
    s.cell(i,4,f'=IF($C$8=0,0,C{i}/$C$8)').font=BLK
    s.cell(i,3).number_format="#,##0"; s.cell(i,4).number_format="0.0%"
s.cell(8,1,"Total").font=BOLD; s.cell(8,2,"=SUM(B3:B7)").font=BOLD; s.cell(8,3,"=SUM(C3:C7)").font=BOLD; s.cell(8,3).number_format="#,##0"; s.cell(8,4,"=SUM(D3:D7)").number_format="0.0%"
s["A11"]="Assets by issuer"; s["A11"].font=Font(name=F,bold=True,size=12)
hdr(s,12,["Issuer","# ETFs","AUM ($M)","Avg total score","Uses S&P today?"])
issuers=sorted({r["Fund name"] and r["Issuer"] for r in rows},key=lambda x:-sum(float(r["AUM ($M)"]) for r in rows if r["Issuer"]==x))
for i,iss in enumerate(issuers,13):
    s.cell(i,1,iss).font=BLK
    s.cell(i,2,f'=COUNTIF(Prospects!$C$4:$C${last},A{i})').font=GRN
    s.cell(i,3,f'=SUMIF(Prospects!$C$4:$C${last},A{i},Prospects!$D$4:$D${last})').font=GRN; s.cell(i,3).number_format="#,##0"
    s.cell(i,4,f'=AVERAGEIF(Prospects!$C$4:$C${last},A{i},Prospects!$L$4:$L${last})').font=GRN; s.cell(i,4).number_format="0.0"
    s.cell(i,5,f'=IF(COUNTIFS(Prospects!$C$4:$C${last},A{i},Prospects!$G$4:$G${last},"S&P DJI")>0,"Yes","No")').font=GRN
widths(s,[26,9,12,15,16])

# ---------------- Campaign tracker
t=wb.create_sheet("Campaign Tracker")
t["A1"]="Planned 8-week outreach (no contact made yet — stages are targets)"; t["A1"].font=Font(name=F,bold=True,size=12)
t["A2"]="Stage probabilities (assumption):"; t["A2"].font=BOLD
stages=[("Not contacted",0.0),("Intro meeting",0.10),("Product demo",0.25),("Data trial",0.40),("Proposal",0.60),("Signed",1.0)]
for j,(st,pr) in enumerate(stages):
    t.cell(3,1+j*2,st).font=BLK; c=t.cell(3,2+j*2,pr); c.font=BLUE; c.number_format="0%"
hdr(t,5,["Track","Ticker","Issuer","AUM ($M)","Total score","Pitch angle","Planned first step","Target week","Target stage (wk 8)","Stage prob.","Owner","Status today"])
# top 10 by rank via INDEX/MATCH
plan={1:"Indonesia/SE Asia benchmark refresh",}
for k in range(1,11):
    r=5+k
    track_a = k<=6
    key = k if track_a else k-6
    keycol = "$M$4:$M$%d"%last if track_a else "$Q$4:$Q$%d"%last
    t.cell(r,1,("A-%d"%key) if track_a else ("B-%d"%key)).font=BLK
    m=f'MATCH({key},Prospects!{keycol},0)'
    t.cell(r,2,f'=INDEX(Prospects!$A$4:$A${last},{m})').font=GRN
    t.cell(r,3,f'=INDEX(Prospects!$C$4:$C${last},{m})').font=GRN
    t.cell(r,4,f'=INDEX(Prospects!$D$4:$D${last},{m})').font=GRN; t.cell(r,4).number_format="#,##0"
    t.cell(r,5,f'=INDEX(Prospects!$L$4:$L${last},{m})').font=GRN
    t.cell(r,6,"Track A: EM/Asia sleeve - S&P EM BMI family incl. Indonesia; SPEM ($15.6B) as reference client" if track_a else "Track B: Indonesia/SE Asia beachhead - S&P country index as alternative or new share class").font=BLK
    t.cell(r,7,"Email + one-pager to ETF product team" if track_a else "Intro via regional sales; share FAQ and EIDO pricing study").font=BLUE
    t.cell(r,8,(1 if key<=3 else 2) if track_a else 3).font=BLUE
    t.cell(r,9,"Intro meeting" if track_a else ("Product demo" if key<=2 else "Intro meeting")).font=BLUE
    t.cell(r,10,f'=IFERROR(INDEX($B$3:$L$3,MATCH(I{r},$A$3:$K$3,0)),0)').font=BLK; t.cell(r,10).number_format="0%"
    t.cell(r,11,"Sales Strategy intern").font=BLUE
    t.cell(r,12,"Not contacted").font=BLUE
t["A17"]="Track A = top 6 overall by score (big funds, long sales cycle). Track B = top 4 Indonesia/SE Asia funds. Stage probabilities are conditional on reaching that stage; the unconditional 3-year win odds from real switch data are ~1-4% per fund (see quant_analysis.md)."; t["A17"].font=Font(name=F,italic=True)
widths(t,[6,8,18,11,10,62,38,11,17,10,20,14])

# ---------------- Pricing
q=wb.create_sheet("Pricing")
q["A1"]="Licensing revenue scenarios (fee anchored to S&P Global FY2025 10-K; cap is an assumption)"; q["A1"].font=Font(name=F,bold=True,size=12)
q["A3"]="License fee (bps of fund AUM per year)"; q["B3"]=2.0; q["B3"].font=BLUE; q["B3"].fill=YEL; q["B3"].number_format="0.00"
q["C3"]="Anchor: S&P Indices asset-linked fees $1,206M / avg ETF AUM $4.772T = 2.53 bps (FY2025 10-K; upper bound, includes mutual funds)."
q["A4"]="Cap: fee cannot exceed this share of the fund's expense ratio"; q["B4"]=1/3; q["B4"].font=BLUE; q["B4"].fill=YEL; q["B4"].number_format="0%"
q["C4"]="Assumption: an issuer won't pay more than a third of its own fee to the index provider."
hdr(q,6,["Track","Ticker","AUM ($M)","Fund expense ratio","Fee rate used","License fee ($/yr)","Stage prob. (wk 8)","Weighted ($/yr)"])
for k in range(1,11):
    r=6+k; tr=5+k
    q.cell(r,1,f"='Campaign Tracker'!A{tr}").font=GRN
    q.cell(r,2,f"='Campaign Tracker'!B{tr}").font=GRN
    q.cell(r,3,f"='Campaign Tracker'!D{tr}").font=GRN; q.cell(r,3).number_format="#,##0"
    q.cell(r,4,f"=INDEX(Prospects!$E$4:$E${last},MATCH(B{r},Prospects!$A$4:$A${last},0))").font=GRN; q.cell(r,4).number_format="0.00%"
    q.cell(r,5,f"=MIN($B$3/10000,D{r}*$B$4)").number_format="0.000%"
    q.cell(r,6,f"=C{r}*1000000*E{r}").number_format="$#,##0"
    q.cell(r,7,f"='Campaign Tracker'!J{tr}").font=GRN; q.cell(r,7).number_format="0%"
    q.cell(r,8,f"=F{r}*G{r}").number_format="$#,##0"
q.cell(17,2,"Total").font=BOLD
for col in "FH": q[f"{col}17"]=f"=SUM({col}7:{col}16)"; q[f"{col}17"].font=BOLD; q[f"{col}17"].number_format="$#,##0"
q["A20"]="Sensitivity: top-10 license revenue if all signed, by fee level"; q["A20"].font=BOLD
hdr(q,21,["Fee (bps)","Total ($/yr)"])
for i,bp in enumerate([1.0,1.5,2.0,2.53],22):
    q.cell(i,1,bp).font=BLUE; q.cell(i,1).number_format="0.00"
    q.cell(i,2,f"=SUMPRODUCT(C7:C16*1000000*((A{i}/10000<D7:D16*$B$4)*A{i}/10000+(A{i}/10000>=D7:D16*$B$4)*D7:D16*$B$4))").number_format="$#,##0"
q["A28"]="Win probabilities and the optimal sales plan come from the quant model: see quant_analysis.md and quant_strategy_table.csv."; q["A28"].font=Font(name=F,italic=True)
widths(q,[58,10,12,16,14,18,16,18])

for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if c.font and c.font.name!="Arial": c.font=Font(name=F,bold=c.font.bold,color=c.font.color,size=c.font.size)
wb.save("SP_Index_GTM_Workbook.xlsx"); print("ok")
