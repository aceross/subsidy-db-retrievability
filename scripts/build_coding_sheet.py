"""Build the blank coding sheet for the subsidy database retrievability study.

The record data below were copied from the database on 25 September 2026 and
checked against the official list exports in data/raw/ (every field matched).
Running this script again rebuilds the blank sheet; it refuses to overwrite a
sheet that already exists, so filled-in coding is never lost. Use --force only
to rebuild a sheet you have not started filling in.

Run from the repository root:
    python3 scripts/build_coding_sheet.py
"""
import sys
from pathlib import Path
from datetime import date, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
from draw_sample import mulberry32

D = lambda s: datetime.strptime(s, "%d %b %Y").date()

ARIAL = "Arial"
F_BASE = Font(name=ARIAL, size=10)
F_BOLD = Font(name=ARIAL, size=10, bold=True)
F_TITLE = Font(name=ARIAL, size=13, bold=True)
F_DRAFT = Font(name=ARIAL, size=10, color="0000FF")
F_EX = Font(name=ARIAL, size=10, italic=True, color="7F7F7F")
F_HEAD = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
FILL_HEAD = PatternFill("solid", fgColor="1F3864")
FILL_GROUP = PatternFill("solid", fgColor="D9E1F2")
FILL_REC = PatternFill("solid", fgColor="F2F2F2")
FILL_IN = PatternFill("solid", fgColor="FFFF00")
FILL_EX = PatternFill("solid", fgColor="EDEDED")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

PROTOCOL = "protocol.md in the repository, exported at the freeze"
SITE = "https://prod-transparency-db-publicsearch-portal-deploy.azurewebsites.net"

# ---------- data transcribed from the database, 25 Sep 2026 ----------
# role, k, id, recipient, authority, id_type, id_no, amount, awarded, published, created, title_note, q3, q5, q5_note, pre_notes
STANDALONE = [
 ("Main",1,12691,"Central Research Laboratory Hayes Ltd","Greater London Authority","Company Registration Number","11462530","£903,234","24 Jul 2023","30 Nov 2023","30 Nov 2023","(title blank)","Central Research Laboratory Hayes","local investment","Description is UKSPF boilerplate; weak basis",""),
 ("Main",2,14833,"54North Homes","Leeds City Council","Charity Number","16826","£700,000","20 Mar 2024","21 Mar 2024","21 Mar 2024","(title blank)",None,"affordable homes","",""),
 ("Main",3,52594,"Post Office Limited","Department for Business and Trade","Company Registration Number","02154540","£141,841,811","19 Mar 2026","20 Mar 2026","20 Mar 2026","Post Office Restructuring Subsidy: Remediation Unit and Inquiry costs and IR35 liability","Post Office","restructuring remediation","",""),
 ("Main",4,12223,"Adastra Hall Hassocks Community Association","Mid Sussex District Council","Charity Number","1201464","£224,139","16 Oct 2023","31 Oct 2023","31 Oct 2023","(title blank)",None,"village hall","",""),
 ("Main",5,13891,"The Penllergaer Trust","City and County of Swansea","Charity Number","1082128","£22,900","22 Sep 2024","26 Feb 2024","26 Feb 2024","(title blank)",None,"nature woods","","Award date is after publication date (D6 candidate)"),
 ("Main",6,69531,"Kellen Homes Limited","Greater Manchester Combined Authority","Company Registration Number","12807501","£3,500,000","28 Aug 2026","04 Sep 2026","04 Sep 2026","GMCA Brownfield Housing Subsidy Scheme","Kellen Homes","brownfield housing","",""),
 ("Main",7,22661,"Millport Town Hall","North Ayrshire Council","Charity Number","049279","£735,321","23 Jul 2024","13 Nov 2024","13 Nov 2024","(title blank)",None,"regeneration island","Recipient-name words excluded","Re-upload of award 21024, first published 9 Oct 2024 and deleted"),
 ("Main",8,10682,"WESTERNGECO LIMITED","Aberdeenshire Council","Company Registration Number","01389716","£354,691","09 Mar 2023","30 May 2023","30 May 2023","(title blank)","WESTERNGECO","acoustic sensing","",""),
 ("Main",9,68966,"H.G. Sites (DSA4) Limited","Sheffield City Council","Company Registration Number","13298279","£1,987,000","31 Jul 2026","13 Aug 2026","13 Aug 2026","DSA Plot 3F, Doncaster","H.G. Sites (DSA4)","industrial development","Title is a plot reference; words from description",""),
 ("Main",10,12682,"Gairloch and Loch Ewe Action Forum","The National Lottery Community Fund (TNLCF)","Company Registration Number","SC220037","£337,724","06 Sep 2023","29 Nov 2023","29 Nov 2023","(title blank)",None,"Shieling café","Accented character kept deliberately",""),
 ("Main",11,50466,"Lovell Partnerships Limited","West Midlands Combined Authority","Company Registration Number","02387333","£126,750","16 Sep 2025","15 Dec 2025","15 Dec 2025","(title blank)","Lovell Partnerships","residential development","",""),
 ("Main",12,13529,"Pobl Group","City and County of Swansea","VAT Number","790418615","£980,852","10 Jan 2024","22 Jan 2024","22 Jan 2024","(title blank)",None,"green infrastructure","",""),
 ("Main",13,69613,"Wakefield District Citizens Advice Bureaux","Wakefield Council","Company Registration Number","03229045","£656,793","11 Aug 2026","22 Sep 2026","22 Sep 2026","Crisis and Resilience Fund: Citizens Advice Outreach Provision",None,"outreach provision","Fund and recipient words excluded",""),
 ("Main",14,42722,"Harrogate (White Rose) Theatre Limited","The North Yorkshire Council","Company Registration Number","00679960","£282,000","16 Oct 2025","03 Nov 2025","03 Nov 2025","(title blank)","Harrogate (White Rose) Theatre","cultural strategy","",""),
 ("Main",15,41038,"Tullie House Museum and Art Gallery Trust","Historic Buildings and Monuments Commission for England","Charity Number","1143235","£200,000","10 Jul 2025","29 Aug 2025","29 Aug 2025","(title blank)",None,"vacant properties","",""),
 ("Main",16,12319,"Travaux Sauvages Limited","Cornwall Council","Company Registration Number","06161282","£995,000","16 Aug 2023","07 Nov 2023","07 Nov 2023","(title blank)","Travaux Sauvages","cultural events","Words are also the programme strand name; confirm",""),
 ("Main",17,52123,"Midland Heart Limited","West Midlands Combined Authority","Company Registration Number","IP30069R","£1,095,045","04 Dec 2025","12 Feb 2026","12 Feb 2026","WMCA Devolved Buildings’ Retrofit Pilot 2025-28. Stage 1 Development Funding. Warm Homes Social Housing Fund (WHSHF).","Midland Heart","retrofit pilot","",""),
 ("Main",18,16989,"Cardiff University","Cardiff Capital Region","Charity Number","1136855","£3,966,743","06 Jun 2024","21 Jun 2024","21 Jun 2024","(title blank)",None,"cyber innovation","",""),
 ("Main",19,40920,"Worksop Priory Gatehouse Community Trust","Historic Buildings and Monuments Commission for England","Charity Number","1135157","£178,147","10 Jul 2025","19 Aug 2025","19 Aug 2025","(title blank)",None,"repair redecoration","Recipient-name words excluded",""),
 ("Main",20,25832,"Wigtown Festival Company","VisitScotland","Charity Number","037984","£20,000","15 Oct 2024","24 Jan 2025","24 Jan 2025","(title blank)",None,"N/A","Description is legal-basis boilerplate only (D7 candidate)",""),
 ("Pilot",21,14391,"City and County of Swansea","The Trustees of the National Heritage Memorial Fund","VAT Number","655608223","£1,428,119","15 Dec 2023","13 Mar 2024","13 Mar 2024","(title blank)",None,"heritage buildings","",""),
 ("Pilot",22,25887,"ST. Magnus Festival","VisitScotland","Company Registration Number","SC073825","£8,000","26 Mar 2024","24 Jan 2025","24 Jan 2025","(title blank)",None,"N/A","Description is legal-basis boilerplate only (D7 candidate)",""),
 ("Pilot",23,17855,"Impact Network NI","DLUHC","Company Registration Number","NI042845","£250,000","05 Sep 2023","03 Jul 2024","03 Jul 2024","(title blank)",None,"N/A","Description describes the fund, not the project (D7 candidate)",""),
]

# role, k, sc, name, authority, start, end, budget, confirmed, published, created, modified, s2, s3, s3_note
SCHEMES = [
 ("Main",1,"SC11030","Biomanufacturing Fund","Department for Science, Innovation and Technology","25 May 2023","31 Jan 2025","£38,000,000","25 May 2023","06 Feb 2024","06 Feb 2024","06 Feb 2024",None,"biomanufacturing","One distinctive word only"),
 ("Main",2,"SC10910","Energy Bills Discount Scheme (EBDS) support for Energy and Trade Intensive Industries (ETIIs)","Department for Energy Security and Net Zero","01 Apr 2023","31 Mar 2024","£936,000,000","24 Apr 2023","21 Jul 2023","21 Jul 2023","21 Jul 2023","Energy Bills Discount support for Energy and Trade Intensive Industries","energy bills",""),
 ("Main",3,"SC11221","Forest For the Nation","DEFRA","20 Feb 2024","31 Mar 2030","£9,000,000","20 Feb 2024","28 Nov 2024","28 Nov 2024","05 Dec 2024",None,"forest nation",""),
 ("Main",4,"SC10936","Grange Farm, Market Rasen Supported Living Accommodation","Lincolnshire County Council","01 Sep 2024","01 Sep 2054","£4,691,737","14 Apr 2023","04 Sep 2023","04 Sep 2023","04 Sep 2023",None,"supported living",""),
 ("Main",5,"SC11375","York & North Yorkshire Combined Authority Carbon Negative Challenge Fund Subsidy Scheme","York and North Yorkshire Combined Authority","06 Aug 2025","31 Mar 2028","£10,000,000","24 Jul 2025","06 Aug 2025","06 Aug 2025","06 Aug 2025","York & North Yorkshire Combined Authority Carbon Negative Challenge Fund","carbon negative",""),
 ("Main",6,"SC11239","Toyota Lean Clusters Wales","Welsh Government","01 Apr 2025","31 Mar 2030","£2,000,000","16 Dec 2024","17 Jan 2025","17 Jan 2025","17 Jan 2025",None,"lean clusters",""),
 ("Main",7,"SC11205","City Living grant scheme","Derby City Council","10 Oct 2024","31 Mar 2025","£2,000,000","10 Oct 2024","31 Oct 2024","31 Oct 2024","01 Nov 2024","City Living grant","city living","'City' also appears in the authority name; kept as part of the scheme's name"),
 ("Main",8,"SC10998","iAero iFACTORe","Somerset Council","01 Nov 2023","31 Mar 2024","£145,500","07 Dec 2023","07 Dec 2023","07 Dec 2023","07 Dec 2023",None,"iFACTORe","Two-word version would equal S1"),
 ("Main",9,"SC11263","RSL Loans - For newbuilds or purchase Existing Dwellings 2024-25","Welsh Government","14 Mar 2025","31 Mar 2055","£15,000,000","03 Mar 2025","03 Mar 2025","03 Mar 2025","12 May 2025","RSL Loans - For newbuilds or purchase Existing Dwellings","loans newbuilds",""),
 ("Main",10,"SC11529","Lowland Peat Water Implementation Grant","DEFRA","01 Jun 2026","31 Mar 2030","£39,030,000","01 Apr 2026","03 Jun 2026","03 Jun 2026","03 Jun 2026",None,"lowland peat",""),
 ("Pilot",11,"SC11100","Welsh Marine and Fisheries Scheme: General Funding Round","Welsh Government","29 Feb 2024","31 Mar 2025","£1,000,000","29 Feb 2024","14 May 2024","14 May 2024","14 May 2024","Welsh Marine and Fisheries: General Funding Round","marine fisheries",""),
 ("Pilot",12,"SC10824","Retail, Hospitality and Leisure Scheme 2023/2024","Sefton Metropolitan Borough Council","01 Apr 2023","31 Mar 2024","£10,000,000","09 Mar 2023","16 Mar 2023","16 Mar 2023","16 Mar 2023","Retail, Hospitality and Leisure","retail hospitality",""),
]

# seq, id, standalone, sc, scheme, authority, recipient, id_type, id_no, amount, form, awarded, published, created
SECONDARY = [
 (1,23816,"No","SC10111","Enterprise Investment Scheme","HMRC","MNAI DATA SOLUTIONS LTD","Company Registration Number","11057060","","Tax measures (tax credit, or tax/duty exemption)","06 Sep 2023","03 Dec 2024","03 Dec 2024"),
 (2,53920,"No","SC11320","The Clean Industry Bonus","Department for Energy Security and Net Zero","NORFOLK VANGUARD WEST LIMITED","Company Registration Number","08141115","£35,136,054","Other - Extra CfD Payments","14 Jan 2026","20 Apr 2026","20 Apr 2026"),
 (3,67690,"No","SC11300","Heat Network Efficiency Scheme (HNES) 2025-28","Department for Energy Security and Net Zero","Roffey Homes Ltd","Company Registration Number","00657938","£19,167","Direct Grant","29 Apr 2026","08 Jul 2026","08 Jul 2026"),
 (4,49429,"No","SC10150","The Climate Change Agreement","HMRC","Marlow Foods Limited","VAT Number","813044469","","Tax measures (tax credit, or tax/duty exemption)","31 Dec 2024","15 Dec 2025","15 Dec 2025"),
 (5,40383,"No","SC11040","Housing with Care Fund (HCF)","Welsh Government","Carmarthenshire County Council","VAT Number","655602633","£225,883","Direct Grant","26 Mar 2025","22 Jul 2025","22 Jul 2025"),
 (6,46899,"No","SC10111","Enterprise Investment Scheme","HMRC","CAMASCOPE LTD","Company Registration Number","09544682","","Tax measures (tax credit, or tax/duty exemption)","17 Jan 2025","04 Dec 2025","04 Dec 2025"),
 (7,17504,"No","SC11036","Transitional Accommodation Capital Funding Programme (TACP)","Welsh Government","Cartrefi Conwy Cyfyngedig","Company Registration Number","IP030457","£182,133","Direct Grant","26 Mar 2024","26 Jun 2024","26 Jun 2024"),
 (8,49617,"No","SC10178","Welsh Government Environmental Protection Aid","Welsh Government","Wales West HA","Registered Society","21114R","£6,085,540","Direct Grant","25 Jun 2025","15 Dec 2025","15 Dec 2025"),
 (9,67557,"Yes","","(standalone)","Greater Manchester Combined Authority","21 Living Residential Limited","Company Registration Number","14766423","£475,000","Direct Grant","30 Jun 2026","03 Jul 2026","03 Jul 2026"),
 (10,14751,"No","SC10635","Healthy Living","UKRI Innovate UK","10077190-QUEST MEAT LTD","companies house number","13593704","£279,328","Direct Grant","20 Sep 2023","18 Mar 2024","18 Mar 2024"),
 (11,55737,"No","SC10854","The Leaseholder Support Scheme","Welsh Government","Codi Homes Communities Ltd Codi House","Company Registration Number","IP20180R","£71,400","Direct Grant","23 Mar 2026","18 May 2026","18 May 2026"),
 (12,29950,"No","SC10432","Small or medium-sized enterprise (SME) R&D tax relief","HMRC","INVESTOO LTD","Company Registration Number","10497349","","Tax measures (tax credit, or tax/duty exemption)","17 Nov 2023","05 Feb 2025","05 Feb 2025"),
 (13,66770,"Yes","","(standalone)","MHCLG","Energy Transition Zone Ltd.","Company Registration Number","SC697431","£8,782,617","Direct Grant","18 Mar 2026","17 Jun 2026","17 Jun 2026"),
 (14,44118,"No","SC10111","Enterprise Investment Scheme","HMRC","PATCHS HEALTH LTD","Company Registration Number","09108913","","Tax measures (tax credit, or tax/duty exemption)","15 Aug 2024","04 Dec 2025","04 Dec 2025"),
 (15,45933,"No","SC10111","Enterprise Investment Scheme","HMRC","CINEMERSIVE LABS LTD","Company Registration Number","14328866","","Tax measures (tax credit, or tax/duty exemption)","23 Apr 2024","04 Dec 2025","04 Dec 2025"),
 (16,54633,"Yes","","(standalone)","York and North Yorkshire Combined Authority","Pro-Development Ltd","Company Registration Number","07739982","£34,200","Direct Grant","09 Jan 2026","07 May 2026","07 May 2026"),
 (17,59007,"No","SC10919","Affordable Homes Programme 2021 to 2026","Homes England","McCarthy Stone (Shared Ownership) Limited","Company Registration Number","06622199","£100,719","Direct Grant","17 Nov 2025","12 Jun 2026","12 Jun 2026"),
 (18,44452,"No","SC10111","Enterprise Investment Scheme","HMRC","GOOD CLUBS LTD","Company Registration Number","10525309","","Tax measures (tax credit, or tax/duty exemption)","21 Oct 2024","04 Dec 2025","04 Dec 2025"),
 (19,42351,"No","SC11374","Arts Council England Museum Renewal Fund 2025-26","Arts Council England","The Bowes Museum","Company Registration Number","03879872","£171,909","Direct Grant","03 Oct 2025","08 Oct 2025","08 Oct 2025"),
 (20,66940,"No","SC10624","Homes for Londoners: Affordable Homes Programme 2021-2026","Greater London Authority","Major Housing Association Ltd","Company Registration Number","07252320","£6,380,000","Direct Grant","11 Feb 2026","29 Jun 2026","29 Jun 2026"),
 (21,24829,"No","SC10111","Enterprise Investment Scheme","HMRC","CLOUDSMITH LTD","Company Registration Number","NI653568","","Tax measures (tax credit, or tax/duty exemption)","17 Nov 2023","03 Dec 2024","03 Dec 2024"),
 (22,48418,"No","SC10111","Enterprise Investment Scheme","HMRC","MIGHTY SLICE LTD","Company Registration Number","13522567","","Tax measures (tax credit, or tax/duty exemption)","09 Dec 2024","04 Dec 2025","04 Dec 2025"),
 (23,28078,"No","SC10432","Small or medium-sized enterprise (SME) R&D tax relief","HMRC","SCD GROUP LTD","Company Registration Number","03307132","","Tax measures (tax credit, or tax/duty exemption)","29 Jun 2023","31 Jan 2025","31 Jan 2025"),
 (24,59758,"No","SC10919","Affordable Homes Programme 2021 to 2026","Homes England","Platform Housing Group Limited","Company Registration Number","IP032239","£133,980","Direct Grant","30 Sep 2025","12 Jun 2026","12 Jun 2026"),
 (25,52158,"No","SC10843","Farming in Protected Landscapes Programme","DEFRA","[farm partnership, not named]","Company Registration Number","00000000","£106,833","Direct Grant","20 Sep 2023","17 Feb 2026","17 Feb 2026"),
 (26,53641,"No","SC11322","Business Rates Relief for Film Studios","Ealing Council","Black Island Studios Ltd","Company Registration Number","02600089","£166,750","Other - business rates relief","06 Mar 2025","08 Apr 2026","08 Apr 2026"),
 (27,21059,"No","SC11110","Screen Scotland Film Development and Production Fund","Creative Scotland","TORNADO FILM LTD","Company Registration Number","15055013","£700,000","Direct Grant","25 Jan 2024","14 Oct 2024","14 Oct 2024"),
 (28,42082,"No","SC10659","BFI: support for Development, Production and Distribution","BFI","Agile Stuffed Limited","Company Registration Number","16512196","£1,030,000","Other - Recoupable Grant","20 Aug 2025","15 Sep 2025","15 Sep 2025"),
 (29,67203,"No","SC11247","Arts Council England Extension awards up to £1million subsidy scheme","Arts Council England","Scarborough Theatre Trust Ltd","Charity Number","253606","£692,900","Direct Grant","25 Jun 2026","01 Jul 2026","01 Jul 2026"),
 (30,42493,"No","SC10961","Certain Acquisitions by Registered Social Landlords","HMRC","Abri Group Limited","Company Registration Number","RS008537","","Tax measures (tax credit, or tax/duty exemption)","09 May 2025","06 May 2026","31 Oct 2025"),
 (31,36366,"No","SC11032","Sustainable Farming Incentive 2023","DEFRA","DPG SERVICES LTD","Company Registration Number","13739172","£279,614","Direct Grant","01 Jul 2024","01 Apr 2025","01 Apr 2025"),
 (32,43970,"No","SC10111","Enterprise Investment Scheme","HMRC","LIVE IT GROUP LTD","Company Registration Number","08432364","","Tax measures (tax credit, or tax/duty exemption)","02 Apr 2024","04 Dec 2025","04 Dec 2025"),
 (33,55562,"No","SC11189","Welsh Government Social Housing Grant Scheme","Welsh Government","United Welsh Housing Association Limited","Company Registration Number","IP26623R","£4,438,258","Direct Grant","10 Mar 2025","11 May 2026","11 May 2026"),
 (34,46531,"No","SC10111","Enterprise Investment Scheme","HMRC","THE ALTERNATIVE PALLET COMPANY LTD","Company Registration Number","06646163","","Tax measures (tax credit, or tax/duty exemption)","23 Dec 2024","04 Dec 2025","04 Dec 2025"),
 (35,31050,"No","SC10747","Advanced Propulsion Centre","UKRI Innovate UK","10115504-BCW TREATMENTS LIMITED","companies house number","09549116","£142,500","Direct Grant","13 Nov 2024","28 Feb 2025","28 Feb 2025"),
]
AWAITING = [68766, 68769, 39897, 52059]  # secondary draws found Awaiting Approval

# drawSecondarySet (scripts/browser/draw_in_browser.js) drew 1 + floor(rnd() * 69725)
# from mulberry32(20260925), skipping repeats, until 35 awards were kept. Replaying it
# recovers every ID drawn; the kept and Awaiting Approval IDs must fall out of it.
kept_ids = [rec[1] for rec in SECONDARY]
rnd, DRAWS = mulberry32(20260925), []
while kept_ids[-1] not in DRAWS and len(DRAWS) < 400:
    i = 1 + int(rnd() * 69725)
    if i not in DRAWS:
        DRAWS.append(i)
if [i for i in DRAWS if i in kept_ids] != kept_ids or len(DRAWS) != 63 or not set(AWAITING) <= set(DRAWS):
    sys.exit("Replaying the secondary draw does not reproduce the kept and Awaiting Approval IDs.")

wb = Workbook()

def style_range(ws, rng, font=None, fill=None, border=True, align=WRAP):
    for row in ws[rng]:
        for c in row:
            if font: c.font = font
            if fill: c.fill = fill
            if border: c.border = BOX
            if align: c.alignment = align

def set_widths(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

yn = DataValidation(type="list", formula1='"Y,N,NA"', allow_blank=True)
fcode = DataValidation(type="list", formula1='"F1,F2,F3,F4,F5,F6,F7,F8"', allow_blank=True)

# ---------------- Read me ----------------
ws = wb.active
ws.title = "Read me"
rows = [
 ("Subsidy database retrievability: coding sheet", None),
 ("Built 25 September 2026 from the public Search for UK subsidies service. The protocol governs every rule used here.", None),
 ("Protocol", PROTOCOL),
 ("Service used", SITE),
 ("", None),
 ("How to use this sheet", None),
 ("1. Confirm or edit the blue draft queries (Q3, Q5 on Standalone; S2, S3 on Schemes). Fill Q2, Q4 and S4 queries in the yellow cells.", None),
 ("2. When every query cell is final, freeze the sheet as set out under \"Freezing the protocol\" in the README. Do not edit query cells after that.", None),
 ("3. Run the pilots first (Role = Pilot). Fix only mechanical problems; record any change on the Draw log tab.", None),
 ("4. Run the main records in one sitting. Fill the yellow outcome cells: hit on page 1 (Y/N/NA), rank, total results, hit within five pages (Y/N/NA).", None),
 ("5. For any record no query found, enter one failure code. Add entry-defect flags (D1 to D7) whatever the search outcome.", None),
 ("6. The Summary tab updates itself. It counts Role = Main only; the Example and Pilot rows are excluded.", None),
 ("", None),
 ("Colour key", None),
 ("Grey fill", "Copied from the database record on 25 Sep 2026. Do not edit."),
 ("Blue text", "Draft query written under the protocol rules. Confirm before freezing."),
 ("Yellow fill", "You fill this in."),
 ("Italic grey row", "Worked example showing the expected format. Not data; excluded from the Summary."),
 ("", None),
 ("NA means the query does not apply to that record (for example, Q3 when the short form equals the recorded name). NA rows are left out of the denominator.", None),
 ("One recipient in the secondary set is a family farm partnership; its name is withheld here and must not appear in the post.", None),
]
for i, (a, b) in enumerate(rows, start=1):
    ws.cell(row=i, column=1, value=a).font = F_BASE
    if b:
        c = ws.cell(row=i, column=2, value=b); c.font = F_BASE
        if b.startswith("http"):
            c.hyperlink = b; c.font = Font(name=ARIAL, size=10, color="0563C1", underline="single")
ws["A1"].font = F_TITLE
for r in (6, 14):
    ws.cell(row=r, column=1).font = F_BOLD
ws["A15"].fill = FILL_REC
ws["A16"].font = F_DRAFT
ws["A17"].fill = FILL_IN
ws["A18"].font = F_EX; ws["A18"].fill = FILL_EX
set_widths(ws, {"A": 60, "B": 90})
for r in range(1, len(rows) + 1):
    ws.cell(row=r, column=1).alignment = Alignment(wrap_text=False, vertical="top")

# ---------------- Standalone ----------------
ws = wb.create_sheet("Standalone")
rec_cols = ["Role","k","Record ID","Recipient (as recorded)","Authority (as recorded)","ID type","ID number","Amount","Date awarded","Date published","Date created","Lag, published minus awarded (days)","Title, or basis for Q5"]
qnames = [("Q1","Recipient name as recorded"),("Q2","Companies House name"),("Q3","Short form (rule)"),("Q4","Authority, GOV.UK name"),("Q5","What was funded (judgment)")]
sub = ["Query","Page-1 hit","Rank","Total results","Hit within 5 pages"]
tail = ["Found on page 1 by any query","Failure code","Entry-defect flags","Notes","Q5 drafting note","PDFs saved"]
ws["A1"] = "Standalone awards: known-item queries (Task A)"; ws["A1"].font = F_TITLE
ws["A2"] = "Main sample k1 to k20; pilots k21 to k23. Search route: the \"Start search\" question flow."; ws["A2"].font = F_BASE
hdr_row, grp_row = 4, 3
col = 1
for h in rec_cols:
    ws.cell(row=hdr_row, column=col, value=h); col += 1
qstart = {}
for q, label in qnames:
    qstart[q] = col
    ws.cell(row=grp_row, column=col, value=f"{q}: {label}")
    ws.merge_cells(start_row=grp_row, start_column=col, end_row=grp_row, end_column=col + 4)
    for s in sub:
        ws.cell(row=hdr_row, column=col, value=s); col += 1
tail_start = col
for h in tail:
    ws.cell(row=hdr_row, column=col, value=h); col += 1
last_col = col - 1
style_range(ws, f"A{hdr_row}:{get_column_letter(last_col)}{hdr_row}", font=F_HEAD, fill=FILL_HEAD)
style_range(ws, f"{get_column_letter(qstart['Q1'])}{grp_row}:{get_column_letter(tail_start-1)}{grp_row}", font=F_BOLD, fill=FILL_GROUP)

def L(c): return get_column_letter(c)
hitcols = [L(qstart[q] + 1) for q, _ in qnames]

def write_standalone_row(r, rec, example=False):
    (role, k, rid, recip, auth, idt, idn, amt, aw, pub, cr, title, q3, q5, q5note, prenote) = rec
    vals = [role, k, rid, recip, auth, idt, idn, amt, aw if example else D(aw), pub if example else D(pub), cr if example else D(cr), None, title]
    for i, v in enumerate(vals, start=1):
        ws.cell(row=r, column=i, value=v)
    ws.cell(row=r, column=12, value=f"=IF(AND(ISNUMBER(I{r}),ISNUMBER(J{r})),J{r}-I{r},\"\")")
    for c in (9, 10, 11):
        ws.cell(row=r, column=c).number_format = "dd mmm yyyy"
    ws.cell(row=r, column=12).number_format = "0"
    # queries
    q1 = qstart["Q1"]; ws.cell(row=r, column=q1, value=recip)
    q2 = qstart["Q2"]
    q3c = qstart["Q3"]
    if q3 is None:
        ws.cell(row=r, column=q3c, value="N/A: same as Q1"); ws.cell(row=r, column=q3c + 1, value="NA")
    else:
        ws.cell(row=r, column=q3c, value=q3)
    q5c = qstart["Q5"]
    if q5 == "N/A":
        ws.cell(row=r, column=q5c, value="N/A: no project-specific content"); ws.cell(row=r, column=q5c + 1, value="NA")
    else:
        ws.cell(row=r, column=q5c, value=q5)
    # found-by-any formula
    hits = ",".join(f"{h}{r}" for h in hitcols)
    ws.cell(row=r, column=tail_start, value=f"=IF(COUNTIF({hitcols[0]}{r},\"Y\")+COUNTIF({hitcols[1]}{r},\"Y\")+COUNTIF({hitcols[2]}{r},\"Y\")+COUNTIF({hitcols[3]}{r},\"Y\")+COUNTIF({hitcols[4]}{r},\"Y\")>0,\"Y\",IF(COUNTIF({hitcols[0]}{r},\"N\")+COUNTIF({hitcols[1]}{r},\"N\")+COUNTIF({hitcols[2]}{r},\"N\")+COUNTIF({hitcols[3]}{r},\"N\")+COUNTIF({hitcols[4]}{r},\"N\")>0,\"N\",\"\"))")
    ws.cell(row=r, column=tail_start + 3, value=prenote or None)
    ws.cell(row=r, column=tail_start + 4, value=q5note or None)
    # styling
    for c in range(1, 14):
        cell = ws.cell(row=r, column=c); cell.fill = FILL_REC; cell.font = F_BASE; cell.border = BOX; cell.alignment = WRAP
    for q, _ in qnames:
        base = qstart[q]
        for j in range(5):
            cell = ws.cell(row=r, column=base + j); cell.border = BOX; cell.alignment = WRAP; cell.font = F_BASE
            if cell.value is None:
                cell.fill = FILL_IN
        qc = ws.cell(row=r, column=base)
        if q == "Q1":
            qc.fill = FILL_REC
        elif q in ("Q3", "Q5") and qc.value is not None:
            qc.font = F_DRAFT
    for j, h in enumerate(tail):
        cell = ws.cell(row=r, column=tail_start + j); cell.border = BOX; cell.alignment = WRAP; cell.font = F_BASE
        if h in ("Failure code", "Entry-defect flags", "PDFs saved") or (h == "Notes" and cell.value is None):
            cell.fill = FILL_IN
    if example:
        for c in range(1, last_col + 1):
            cell = ws.cell(row=r, column=c); cell.font = F_EX; cell.fill = FILL_EX

# example row
ex = ("Example", "ex", 99999, "Example Widgets Ltd", "Anytown Borough Council", "Company Registration Number", "01234567", "£150,000", None, None, None, "(title blank)", "Example Widgets", "widget factory", "", "Example only; not data")
r = hdr_row + 1
write_standalone_row(r, ex, example=True)
exvals = {qstart["Q1"]+1: "Y", qstart["Q1"]+2: 1, qstart["Q1"]+3: 3, qstart["Q1"]+4: "Y",
          qstart["Q2"]: "EXAMPLE WIDGETS LIMITED", qstart["Q2"]+1: "N", qstart["Q2"]+3: 0, qstart["Q2"]+4: "N",
          qstart["Q3"]+1: "Y", qstart["Q3"]+2: 2, qstart["Q3"]+3: 14, qstart["Q3"]+4: "Y",
          qstart["Q4"]: "Anytown Borough Council", qstart["Q4"]+1: "N", qstart["Q4"]+3: 212, qstart["Q4"]+4: "N",
          qstart["Q5"]+1: "N", qstart["Q5"]+3: 0, qstart["Q5"]+4: "N", tail_start+2: "D4", tail_start+5: "Y"}
for c, v in exvals.items():
    ws.cell(row=r, column=c, value=v)
for c in range(1, last_col + 1):
    ws.cell(row=r, column=c).font = F_EX; ws.cell(row=r, column=c).fill = FILL_EX
first_data = hdr_row + 2
for i, rec in enumerate(STANDALONE):
    write_standalone_row(first_data + i, rec)
last_data = first_data + len(STANDALONE) - 1
for h in hitcols + [L(qstart[q] + 4) for q, _ in qnames]:
    yn.add(f"{h}{first_data}:{h}{last_data}")
fcode.add(f"{L(tail_start+1)}{first_data}:{L(tail_start+1)}{last_data}")
ws.add_data_validation(yn); ws.add_data_validation(fcode)
widths = {"A": 8, "B": 5, "C": 10, "D": 30, "E": 28, "F": 16, "G": 12, "H": 13, "I": 12, "J": 12, "K": 12, "L": 12, "M": 34}
for q, _ in qnames:
    b = qstart[q]; widths[L(b)] = 28
    for j in range(1, 5): widths[L(b + j)] = 9
for j, w in enumerate([12, 10, 14, 40, 36, 8]):
    widths[L(tail_start + j)] = w
set_widths(ws, widths)
ws.freeze_panes = ws.cell(row=hdr_row + 1, column=5)
ws.row_dimensions[hdr_row].height = 42
STAND_HITS = {q: L(qstart[q] + 1) for q, _ in qnames}
STAND_5PP = {q: L(qstart[q] + 4) for q, _ in qnames}
STAND_FIRST, STAND_LAST = first_data, last_data
STAND_LAG = "L"; STAND_FOUND = L(tail_start)

# ---------------- Schemes ----------------
ws = wb.create_sheet("Schemes")
rec_cols = ["Role","k","SC number","Scheme name (as recorded)","Authority (as recorded)","Start date","End date","Budget","Confirmation date","Date published","Date created","Lag, published minus confirmed (days)"]
snames = [("S1","Scheme name as recorded"),("S2","Common name (rule)"),("S3","What it supports (judgment)"),("S4","Authority dropdown, GOV.UK name")]
tail = ["Authority variants in dropdown","Found on page 1 by any query","Failure code","Entry-defect flags","Notes","S3 drafting note","PDFs saved"]
ws["A1"] = "Schemes: known-item queries (Task A)"; ws["A1"].font = F_TITLE
ws["A2"] = "Main sample k1 to k10; pilots k11 and k12. Search route: the schemes list filters."; ws["A2"].font = F_BASE
col = 1
for h in rec_cols:
    ws.cell(row=hdr_row, column=col, value=h); col += 1
sstart = {}
for q, label in snames:
    sstart[q] = col
    ws.cell(row=grp_row, column=col, value=f"{q}: {label}")
    ws.merge_cells(start_row=grp_row, start_column=col, end_row=grp_row, end_column=col + 4)
    for s in sub:
        ws.cell(row=hdr_row, column=col, value=s); col += 1
tail_start = col
for h in tail:
    ws.cell(row=hdr_row, column=col, value=h); col += 1
last_col = col - 1
style_range(ws, f"A{hdr_row}:{L(last_col)}{hdr_row}", font=F_HEAD, fill=FILL_HEAD)
style_range(ws, f"{L(sstart['S1'])}{grp_row}:{L(tail_start-1)}{grp_row}", font=F_BOLD, fill=FILL_GROUP)
shit = [L(sstart[q] + 1) for q, _ in snames]
yn2 = DataValidation(type="list", formula1='"Y,N,NA"', allow_blank=True)
fcode2 = DataValidation(type="list", formula1='"F1,F2,F3,F4,F5,F6,F7,F8"', allow_blank=True)

def write_scheme_row(r, rec, example=False):
    (role, k, sc, name, auth, st, en, bud, conf, pub, cr, mod, s2, s3, s3note) = rec
    vals = [role, k, sc, name, auth,
            st if example else D(st), en if (example or en == "Not applicable") else D(en), bud,
            conf if example else D(conf), pub if example else D(pub), cr if example else D(cr), None]
    for i, v in enumerate(vals, start=1):
        ws.cell(row=r, column=i, value=v)
    ws.cell(row=r, column=12, value=f"=IF(AND(ISNUMBER(I{r}),ISNUMBER(J{r})),J{r}-I{r},\"\")")
    for c in (6, 7, 9, 10, 11):
        ws.cell(row=r, column=c).number_format = "dd mmm yyyy"
    ws.cell(row=r, column=12).number_format = "0"
    ws.cell(row=r, column=sstart["S1"], value=name)
    if s2 is None:
        ws.cell(row=r, column=sstart["S2"], value="N/A: same as S1"); ws.cell(row=r, column=sstart["S2"] + 1, value="NA")
    else:
        ws.cell(row=r, column=sstart["S2"], value=s2)
    ws.cell(row=r, column=sstart["S3"], value=s3)
    ws.cell(row=r, column=tail_start + 1, value=f"=IF(COUNTIF({shit[0]}{r},\"Y\")+COUNTIF({shit[1]}{r},\"Y\")+COUNTIF({shit[2]}{r},\"Y\")+COUNTIF({shit[3]}{r},\"Y\")>0,\"Y\",IF(COUNTIF({shit[0]}{r},\"N\")+COUNTIF({shit[1]}{r},\"N\")+COUNTIF({shit[2]}{r},\"N\")+COUNTIF({shit[3]}{r},\"N\")>0,\"N\",\"\"))")
    ws.cell(row=r, column=tail_start + 5, value=s3note or None)
    for c in range(1, 13):
        cell = ws.cell(row=r, column=c); cell.fill = FILL_REC; cell.font = F_BASE; cell.border = BOX; cell.alignment = WRAP
    for q, _ in snames:
        base = sstart[q]
        for j in range(5):
            cell = ws.cell(row=r, column=base + j); cell.border = BOX; cell.alignment = WRAP; cell.font = F_BASE
            if cell.value is None: cell.fill = FILL_IN
        qc = ws.cell(row=r, column=base)
        if q == "S1": qc.fill = FILL_REC
        elif q in ("S2", "S3") and qc.value is not None: qc.font = F_DRAFT
    for j, h in enumerate(tail):
        cell = ws.cell(row=r, column=tail_start + j); cell.border = BOX; cell.alignment = WRAP; cell.font = F_BASE
        if h in ("Authority variants in dropdown", "Failure code", "Entry-defect flags", "PDFs saved", "Notes"):
            cell.fill = FILL_IN
    if example:
        for c in range(1, last_col + 1):
            cell = ws.cell(row=r, column=c); cell.font = F_EX; cell.fill = FILL_EX

exs = ("Example", "ex", "SC99999", "Anytown Growth Grant Scheme 2024-27", "Anytown Borough Council", None, None, "£2,000,000", None, None, None, None, "Anytown Growth Grant", "growth grant", "")
r = hdr_row + 1
write_scheme_row(r, exs, example=True)
for c, v in {sstart["S1"]+1: "Y", sstart["S1"]+2: 1, sstart["S1"]+3: 1, sstart["S1"]+4: "Y",
             sstart["S2"]+1: "Y", sstart["S2"]+2: 1, sstart["S2"]+3: 2, sstart["S2"]+4: "Y",
             sstart["S3"]+1: "N", sstart["S3"]+3: 0, sstart["S3"]+4: "N",
             sstart["S4"]: "Anytown Borough Council", sstart["S4"]+1: "Y", sstart["S4"]+2: 4, sstart["S4"]+3: 9, sstart["S4"]+4: "Y",
             tail_start: 2, tail_start+3: "D5", tail_start+4: "Example only; not data", tail_start+6: "Y"}.items():
    ws.cell(row=r, column=c, value=v)
for c in range(1, last_col + 1):
    ws.cell(row=r, column=c).font = F_EX; ws.cell(row=r, column=c).fill = FILL_EX
first_data = hdr_row + 2
for i, rec in enumerate(SCHEMES):
    write_scheme_row(first_data + i, rec)
last_data = first_data + len(SCHEMES) - 1
for h in shit + [L(sstart[q] + 4) for q, _ in snames]:
    yn2.add(f"{h}{first_data}:{h}{last_data}")
fcode2.add(f"{L(tail_start+2)}{first_data}:{L(tail_start+2)}{last_data}")
ws.add_data_validation(yn2); ws.add_data_validation(fcode2)
widths = {"A": 8, "B": 5, "C": 10, "D": 36, "E": 28, "F": 12, "G": 12, "H": 13, "I": 12, "J": 12, "K": 12, "L": 12}
for q, _ in snames:
    b = sstart[q]; widths[L(b)] = 30
    for j in range(1, 5): widths[L(b + j)] = 9
for j, w in enumerate([12, 12, 10, 14, 36, 36, 8]):
    widths[L(tail_start + j)] = w
set_widths(ws, widths)
ws.freeze_panes = ws.cell(row=hdr_row + 1, column=5)
ws.row_dimensions[hdr_row].height = 42
SCH_HITS = {q: L(sstart[q] + 1) for q, _ in snames}
SCH_5PP = {q: L(sstart[q] + 4) for q, _ in snames}
SCH_FIRST, SCH_LAST = first_data, last_data
SCH_FOUND = L(tail_start + 1)

# ---------------- Task B audit ----------------
ws = wb.create_sheet("Task B audit")
ws["A1"] = "Task B: monitoring audit"; ws["A1"].font = F_TITLE
ws["A2"] = "\"(seen)\" = observed on 25 Sep 2026. Yellow cells are checked during the run."; ws["A2"].font = F_BASE
hdr = ["Feature", "Standalone awards", "Schemes", "Awards under schemes", "MFA/SPEIA (new search)", "Checked on", "Notes"]
for i, h in enumerate(hdr, start=1):
    ws.cell(row=4, column=i, value=h)
style_range(ws, "A4:G4", font=F_HEAD, fill=FILL_HEAD)
audit = [
 ("Publication date in list view", "No, award date only (seen)", "Yes (seen)", None, "Yes (seen)"),
 ("Publication date on the record", "Yes (seen)", "Yes, with confirmation date (seen)", "Yes (seen)", "Yes (seen)"),
 ("Sort by publication date", "No control; newest entry first, unlabelled (seen)", "No control; newest first (seen)", None, "Yes (seen)"),
 ("Filter by publication date", "No (seen)", "No; start and end dates only (seen)", None, "No; confirmation date only (seen)"),
 ("Filter by sector or region", "Sector only (seen)", "Neither (seen)", None, "Neither (seen)"),
 ("Name or keyword search", None, "Scheme-name box (seen)", None, "Keyword box (seen)"),
 ("Alerts, feed or documented API", "None seen", "None seen", None, "None seen"),
 ("Export", "CSV works: 2,464 rows, 30 fields including published and created dates (25 Sep)", "CSV works: 1,559 rows, 21 fields including confirmation, published and created dates (25 Sep)", None, "Excel/CSV buttons (seen)"),
 ("Records shown with status other than Published", "4 \"Awaiting Approval\" in the list (seen)", None, None, None),
]
for i, row in enumerate(audit, start=5):
    for j, v in enumerate(row, start=1):
        c = ws.cell(row=i, column=j, value=v); c.font = F_BASE; c.border = BOX; c.alignment = WRAP
        if v is None and j > 1: c.fill = FILL_IN
        elif j > 1: c.fill = FILL_REC
    ws.cell(row=i, column=1).font = F_BOLD
    for j in (6, 7):
        c = ws.cell(row=i, column=j); c.fill = FILL_IN; c.border = BOX; c.alignment = WRAP; c.font = F_BASE
        if j == 6: c.number_format = "dd mmm yyyy"
set_widths(ws, {"A": 34, "B": 32, "C": 32, "D": 24, "E": 30, "F": 12, "G": 36})

# ---------------- Secondary awards ----------------
ws = wb.create_sheet("Secondary awards")
ws["A1"] = "Secondary set: 35 awards drawn from the award ID space (publication lag only)"; ws["A1"].font = F_TITLE
ws["A2"] = "Not used for retrieval rates. Tax measures have a 12-month upload allowance; others generally 3 months from confirmation, which these records do not show."; ws["A2"].font = F_BASE
hdr = ["Seq","Record ID","Standalone","SC number","Scheme","Authority","Recipient","ID type","ID number","Amount","Form","Tax measure","Date awarded","Date published","Date created","Lag, published minus awarded (days)","Created differs from published","Lag, tax only","Lag, non-tax only"]
for i, h in enumerate(hdr, start=1):
    ws.cell(row=4, column=i, value=h)
style_range(ws, f"A4:{L(len(hdr))}4", font=F_HEAD, fill=FILL_HEAD)
for i, rec in enumerate(SECONDARY):
    r = 5 + i
    (seq, rid, sa, sc, sch, auth, recip, idt, idn, amt, form, aw, pub, cr) = rec
    vals = [seq, rid, sa, sc, sch, auth, recip, idt, idn, amt, form, None, D(aw), D(pub), D(cr)]
    for j, v in enumerate(vals, start=1):
        c = ws.cell(row=r, column=j, value=v); c.font = F_BASE; c.fill = FILL_REC; c.border = BOX; c.alignment = WRAP
    ws.cell(row=r, column=12, value=f"=IF(ISNUMBER(SEARCH(\"Tax\",K{r})),\"Y\",\"N\")")
    ws.cell(row=r, column=16, value=f"=N{r}-M{r}")
    ws.cell(row=r, column=17, value=f"=IF(O{r}<>N{r},\"Y\",\"N\")")
    ws.cell(row=r, column=18, value=f"=IF(L{r}=\"Y\",P{r},\"\")")
    ws.cell(row=r, column=19, value=f"=IF(L{r}=\"N\",P{r},\"\")")
    for j in (13, 14, 15):
        ws.cell(row=r, column=j).number_format = "dd mmm yyyy"
    for j in range(12, 20):
        c = ws.cell(row=r, column=j); c.font = F_BASE; c.border = BOX
        if j >= 16: c.number_format = "0"
SEC_FIRST, SEC_LAST = 5, 5 + len(SECONDARY) - 1
set_widths(ws, {"A": 5, "B": 9, "C": 9, "D": 9, "E": 32, "F": 24, "G": 30, "H": 16, "I": 11, "J": 12, "K": 24, "L": 8, "M": 12, "N": 12, "O": 12, "P": 11, "Q": 11, "R": 9, "S": 9})
ws.freeze_panes = "E5"
ws.row_dimensions[4].height = 42

# ---------------- Summary ----------------
ws = wb.create_sheet("Summary")
ws["A1"] = "Summary (Role = Main only)"; ws["A1"].font = F_TITLE
ws["A2"] = "95% Wilson intervals, z = 1.96 (cell B3). Blank until outcomes are entered."; ws["A2"].font = F_BASE
ws["A3"] = "z"; ws["B3"] = 1.96
ws["A3"].font = F_BOLD; ws["B3"].font = Font(name=ARIAL, size=10, color="0000FF")
ws["C3"] = "Standard normal quantile for a 95% interval."; ws["C3"].font = F_BASE
hdr = ["Query", "Applicable records", "Page-1 hits", "Page-1 rate", "Wilson low", "Wilson high", "Hits within 5 pages"]
for i, h in enumerate(hdr, start=1):
    ws.cell(row=5, column=i, value=h)
style_range(ws, "A5:G5", font=F_HEAD, fill=FILL_HEAD)

def summary_row(r, label, sheet, role_rng, hit_col, pp_col, first, last):
    ws.cell(row=r, column=1, value=label)
    hr = f"'{sheet}'!${hit_col}${first}:${hit_col}${last}"
    rr = f"'{sheet}'!$A${first}:$A${last}"
    ws.cell(row=r, column=2, value=f"=COUNTIFS({rr},\"Main\",{hr},\"Y\")+COUNTIFS({rr},\"Main\",{hr},\"N\")")
    ws.cell(row=r, column=3, value=f"=COUNTIFS({rr},\"Main\",{hr},\"Y\")")
    ws.cell(row=r, column=4, value=f"=IF(B{r}>0,C{r}/B{r},\"\")")
    n, p, z = f"B{r}", f"D{r}", "$B$3"
    ws.cell(row=r, column=5, value=f"=IF({n}>0,({p}+{z}^2/(2*{n})-{z}*SQRT({p}*(1-{p})/{n}+{z}^2/(4*{n}^2)))/(1+{z}^2/{n}),\"\")")
    ws.cell(row=r, column=6, value=f"=IF({n}>0,({p}+{z}^2/(2*{n})+{z}*SQRT({p}*(1-{p})/{n}+{z}^2/(4*{n}^2)))/(1+{z}^2/{n}),\"\")")
    if pp_col:
        pr = f"'{sheet}'!${pp_col}${first}:${pp_col}${last}"
        ws.cell(row=r, column=7, value=f"=COUNTIFS({rr},\"Main\",{pr},\"Y\")")
    for c in range(1, 8):
        cell = ws.cell(row=r, column=c); cell.font = F_BASE; cell.border = BOX
    for c in (4, 5, 6):
        ws.cell(row=r, column=c).number_format = "0.0%"

r = 6
ws.cell(row=r, column=1, value="Standalone awards").font = F_BOLD; r += 1
for q, lab in qnames:
    summary_row(r, f"{q}: {lab}", "Standalone", None, STAND_HITS[q], STAND_5PP[q], STAND_FIRST, STAND_LAST); r += 1
summary_row(r, "Found on page 1 by any query", "Standalone", None, STAND_FOUND, None, STAND_FIRST, STAND_LAST)
r += 2
ws.cell(row=r, column=1, value="Schemes").font = F_BOLD; r += 1
for q, lab in snames:
    summary_row(r, f"{q}: {lab}", "Schemes", None, SCH_HITS[q], SCH_5PP[q], SCH_FIRST, SCH_LAST); r += 1
summary_row(r, "Found on page 1 by any query", "Schemes", None, SCH_FOUND, None, SCH_FIRST, SCH_LAST)
r += 2
ws.cell(row=r, column=1, value="Publication lag (days)").font = F_BOLD; r += 1
lag_hdr = ["Set", "Records", "Median", "Minimum", "Maximum"]
for i, h in enumerate(lag_hdr, start=1):
    ws.cell(row=r, column=i, value=h)
style_range(ws, f"A{r}:E{r}", font=F_HEAD, fill=FILL_HEAD); r += 1
lag_rows = [
 ("Standalone main sample (published minus awarded)", f"'Standalone'!$L${STAND_FIRST}:$L${STAND_FIRST+19}"),
 ("Schemes main sample (published minus confirmed)", f"'Schemes'!$L${SCH_FIRST}:$L${SCH_FIRST+9}"),
 ("Secondary set, non-tax (published minus awarded)", f"'Secondary awards'!$S${SEC_FIRST}:$S${SEC_LAST}"),
 ("Secondary set, tax measures (published minus awarded)", f"'Secondary awards'!$R${SEC_FIRST}:$R${SEC_LAST}"),
]
for label, rng in lag_rows:
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=f"=COUNT({rng})")
    ws.cell(row=r, column=3, value=f"=IF(COUNT({rng})>0,MEDIAN({rng}),\"\")")
    ws.cell(row=r, column=4, value=f"=IF(COUNT({rng})>0,MIN({rng}),\"\")")
    ws.cell(row=r, column=5, value=f"=IF(COUNT({rng})>0,MAX({rng}),\"\")")
    for c in range(1, 6):
        cell = ws.cell(row=r, column=c); cell.font = F_BASE; cell.border = BOX
        if c >= 3: cell.number_format = "0"
    r += 1
ws.cell(row=r, column=1, value="Secondary awards with created date different from published date")
ws.cell(row=r, column=2, value=f"=COUNTIF('Secondary awards'!$Q${SEC_FIRST}:$Q${SEC_LAST},\"Y\")")
for c in (1, 2): ws.cell(row=r, column=c).font = F_BASE; ws.cell(row=r, column=c).border = BOX
r += 1
ws.cell(row=r, column=1, value="Lag figures are descriptive. No record is called late: award pages do not show the confirmation date the deadline runs from.").font = Font(name=ARIAL, size=9, italic=True)
set_widths(ws, {"A": 52, "B": 16, "C": 12, "D": 12, "E": 12, "F": 12, "G": 16})

# ---------------- Draw log ----------------
ws = wb.create_sheet("Draw log")
ws["A1"] = "Draw log"; ws["A1"].font = F_TITLE
draw_label = {rid: f"K{seq}" for seq, rid, *_ in SECONDARY}
draw_label.update({rid: "AA" for rid in AWAITING})
draw_order = "; ".join(f"{n}. {i} {draw_label.get(i, 'x')}" for n, i in enumerate(DRAWS, start=1))
log = [
 ("Date of draw", "25 Sep 2026"),
 ("Generator", "mulberry32, seed 20260925. First five values 0.475283432751894, 0.34156298893503845, 0.7733166066464037, 0.9350769815500826, 0.8965572987217456 (identical in browser JavaScript and Python)."),
 ("Shuffle", "Fisher–Yates from the last element down: for i = n−1 … 1, j = floor(rnd() × (i+1)), swap. Eligible lists sorted by record ID ascending before shuffling."),
 ("Standalone frame", "Standalone awards list, 25 pages × 100 rows = 2,464 rows; 2,460 Published, 4 Awaiting Approval; 175 awarded before 4 Jan 2023. Eligible: 2,285 (eligible IDs run from 6,344 to 69,725; their sum is 74,699,373)."),
 ("Standalone draw", "Main (first 20 of shuffle): 12691, 14833, 52594, 12223, 13891, 69531, 22661, 10682, 68966, 12682, 50466, 13529, 69613, 42722, 41038, 12319, 52123, 16989, 40920, 25832. Pilots (next 3): 14391, 25887, 17855."),
 ("Schemes frame", "Schemes list, 16 pages, 1,559 rows. Eligible if start date and publication date on or after 4 Jan 2023: 717 (sum of SC numbers 8,050,377)."),
 ("Schemes rule change", "A first pass using publication date only admitted a scheme started in 2020. Start-date condition added before any search; draw rerun."),
 ("Schemes draw", "Main (first 10): SC11030, SC10910, SC11221, SC10936, SC11375, SC11239, SC11205, SC10998, SC11263, SC11529. Pilots (next 2): SC11100, SC10824."),
 ("Secondary set", f"Uniform draws from award IDs 1 to 69,725 (IDs above 69,725 returned empty pages on 25 Sep 2026). 63 IDs drawn: 11 empty, 4 Awaiting Approval ({', '.join(map(str, AWAITING))}), 13 awarded before 4 Jan 2023. 35 kept."),
 ("Secondary draw order", "All 63 IDs drawn, in order, regenerated from the seed; the build checks them against the kept and Awaiting Approval IDs. K = kept, with its Seq on the Secondary awards tab; AA = Awaiting Approval; x = empty or awarded before 4 Jan 2023 (which of the two was not recorded). " + draw_order + "."),
 ("Frames saved to repo", "data/raw/: standaloneawards_export_20260925.csv (official export, 2,464 rows, 30 fields), SHA-256 fe64e1fd2847ed919896db5823de7fe2e2c1a4e54d621149e754eb2232d5960b; subsidyschemes_export_20260925.csv (official export, 1,559 rows, 21 fields), SHA-256 304274f8744c4b9aaab994d85e96d4f762530c9087d03f18dcc3b3888f1a3372; standalone_frame_20260925.csv (list pages as read in the browser), SHA-256 4042dd4c5f1bdce829f3c94e1e7bedca24b2bcbe1a32dcbcf3cd75917b6918aa, identical to the export on record number, recipient, award date and status. data/frames/: minimal frames without names, built by scripts/make_minimal_frames.py. scripts/draw_sample.py reproduces all 35 sampled records in order from either. Every sampled field in this sheet matches the exports."),
 ("Protocol export SHA-256 (enter before the freeze)", None),
 ("Frozen copy SHA-256, from SHA256SUMS (enter after the freeze commit)", None),
 ("Run start (date and time)", None),
 ("Run end (date and time)", None),
 ("Interface changes seen during run", None),
 ("Changes after pilot", None),
]
for i, (a, b) in enumerate(log, start=3):
    c1 = ws.cell(row=i, column=1, value=a); c1.font = F_BOLD; c1.border = BOX; c1.alignment = WRAP
    c2 = ws.cell(row=i, column=2, value=b); c2.font = F_BASE; c2.border = BOX; c2.alignment = WRAP
    c2.fill = FILL_IN if b is None else FILL_REC
set_widths(ws, {"A": 34, "B": 110})

# ---------------- Codes ----------------
ws = wb.create_sheet("Codes")
ws["A1"] = "Codes"; ws["A1"].font = F_TITLE
codes = [
 ("F1", "Failure", "Name variant: legal versus trading name, suffix, or prefix number"),
 ("F2", "Failure", "Partial string fails; only an exact match works"),
 ("F3", "Failure", "Field not searchable on this route"),
 ("F4", "Failure", "Defect in the entry prevents retrieval"),
 ("F5", "Failure", "Present, but beyond page 1"),
 ("F6", "Failure", "Reachable only through another list"),
 ("F7", "Failure", "Ambiguous or duplicate results"),
 ("F8", "Failure", "Other; describe in Notes"),
 ("D1", "Entry defect", "Misspelt name"),
 ("D2", "Entry defect", "Placeholder identifier (for example 00000000)"),
 ("D3", "Entry defect", "Extra text in the name field (project number, address)"),
 ("D4", "Entry defect", "Inconsistent ID-type label"),
 ("D5", "Entry defect", "Authority filed under a variant name"),
 ("D6", "Entry defect", "Impossible date order (award after publication)"),
 ("D7", "Entry defect", "Description carries no project-specific content"),
]
for i, h in enumerate(["Code", "Kind", "Meaning"], start=1):
    ws.cell(row=3, column=i, value=h)
style_range(ws, "A3:C3", font=F_HEAD, fill=FILL_HEAD)
for i, row in enumerate(codes, start=4):
    for j, v in enumerate(row, start=1):
        c = ws.cell(row=i, column=j, value=v); c.font = F_BASE; c.border = BOX
set_widths(ws, {"A": 8, "B": 14, "C": 70})

for s in wb.worksheets:
    s.sheet_view.zoomScale = 100

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "coding" / "subsidy_retrievability_coding_sheet.xlsx"
if out.exists() and "--force" not in sys.argv:
    sys.exit(f"{out} already exists; not overwriting. Use --force to rebuild a blank sheet.")
out.parent.mkdir(parents=True, exist_ok=True)
wb.save(out)
print("saved", out)
