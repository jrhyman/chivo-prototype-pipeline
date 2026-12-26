import json,re
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table
m=json.load(open('matrix.json'))
sample=lambda t: re.fullmatch(r'[+\-]?\$?[\d.,]+ (USD|BTC)',t) is not None
lst=[r for r in m['list'] if not sample(r['en'])]
wb=Workbook()
hdr=PatternFill('solid',fgColor='F3F3F3');wrap=Alignment(wrap_text=True,vertical='top')
def sheet(ws,title,cols,rows,dd=None):
    ws.title=title
    ws.append([c[0] for c in cols])
    for r in rows: ws.append(r)
    for i,c in enumerate(cols):
        L=ws.cell(1,i+1).column_letter; ws.column_dimensions[L].width=c[1]
        ws.cell(1,i+1).fill=hdr; ws.cell(1,i+1).font=Font(bold=True)
    for row in ws.iter_rows(min_row=2,max_row=ws.max_row):
        for c in row: c.alignment=wrap
    ws.freeze_panes='A2'
    if dd:
        dv=DataValidation(type='list',formula1='"OK,Change,Question"',allow_blank=True); ws.add_data_validation(dv); dv.add('%s2:%s%d'%(dd,dd,ws.max_row))
ws=wb.active
rows=[[i+1,r['screens'].replace('(Otp)','R2, L2, P1, C4 (SMS code)'),r['en'],r['es'],None,None,None,None,r['note'] or None,r['state'],r['type']] for i,r in enumerate(lst)]
sheet(ws,'Review list',[('#',5),('Screens',14),('English',44),('Spanish',44),('OK?',10),('Suggested Spanish',40),('Suggested English',40),('Comment',36),('Check: same words elsewhere',40),('State',30),('Type',30)],rows,'E')
ws2=wb.create_sheet()
bs=[r for r in m['byScreen'] if not sample(r['en'])]
sheet(ws2,'By screen',[('Screen',34),('Order',7),('English',46),('Spanish',46),('Kind',18),('Type',30)],[[r['screen'],r['order'],r['en'],r['es'],r['kind'],r['type']] for r in bs])
ws3=wb.create_sheet()
info=[
 ['What this is','Every English and Spanish text in the Chivo 4.0 onboarding prototype, build 780 (Dec 12, 2026), side by side.'],
 ['How to review','Work down the "Review list" tab. Each row is one English/Spanish pair, listed once even if it appears on many screens. In "OK?" choose OK, Change or Question. For a change, write the corrected text in "Suggested Spanish" or "Suggested English".'],
 ['Screens column','The JUMP row codes in the prototype where the text appears (W, R1 to R20, L1 to L15, A1, P1 to P7, C1 to C6). Open the prototype, tap JUMP, and choose that row to see the text in place.'],
 ['State column','"Opening state" = the text is visible when the screen opens. "Other state · name" = the text appears only after something happens on that screen (an error, a second step, a dialog). The name is the internal label of the string.'],
 ['"By screen" tab','The same texts in reading order, screen by screen, as each screen opens. Use it for context. Review marks go on the "Review list" tab only.'],
 ['"Check: same words elsewhere"','Filled when the same English has two different Spanish versions in the prototype, or one Spanish stands for two English texts. Decide whether that is intended.'],
 ['Type column','"App copy" is Chivo’s own text. "Netki SDK stand-in" is the identity-check capture, whose final wording belongs to Netki. "Phone system dialog" is Apple’s or Google’s wording. Those two are shown for context; changes there may not be possible.'],
 ['Placeholders','Text in braces such as {code} or {email} is replaced by a real value in the app. Keep the braces as they are.'],
 ['Not included','Country names and district names in pickers; sample data (names, amounts, dates); the yellow test controls; the DEV notes and the change log, which are for the engineering team.'],
]
ws3.title='Read me'
for r in info: ws3.append(r)
ws3.column_dimensions['A'].width=30; ws3.column_dimensions['B'].width=110
for row in ws3.iter_rows():
    row[0].font=Font(bold=True)
    for c in row: c.alignment=wrap
wb.save('chivo-copy-review-build-780.xlsx')
print('review rows',len(lst),'by screen',len(bs))
import random;random.seed(3)
for r in random.sample(lst,14): print(r['screens'][:22].ljust(23),'|',r['en'][:60].ljust(60),'|',r['es'][:60],'|',r['state'][:40])
print(sum(1 for r in lst if 'Opening' in r['state']),'opening;',sum(1 for r in lst if 'Opening' not in r['state']),'other-state only')
