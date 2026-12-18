"""Rebuild data/MBA202_India_Macro_IB.xlsx (raw input columns only) from the Data tabs
of a folder of Qn_Analysis.xlsx files.
Usage: python tools/rebuild_input_workbook.py <folder_with_Qn_Analysis.xlsx>"""
import sys
import pandas as pd
REF=sys.argv[1]
from openpyxl import Workbook
names = {
 1:'Y C I nominal_Y nominal_C nominal_I CPI IIP repo monthly_inflation_mean',
 2:'Y C I repo inflation real_rate gY gC gI',
 3:'CPI food IIP repo inflation food_inflation gIIP',
 4:'debt deficit interest revenue_exp capital_exp receipts nominal_Y Y fiscal_status GDP_status',
 5:'repo lending deposit credit IIP CPI gIIP inflation MCLR'}
wb=Workbook(); wb.remove(wb.active)
for q,f in names.items():
    f=f.split()
    d=pd.read_excel(f'{REF}/Q{q}_Analysis.xlsx','Data',header=1).iloc[:,1:]
    d=d[d.Period.astype(str).str.match(r'^20\d\d-\d\d(?: Q[1-4])?$')]
    sh=wb.create_sheet(f'Q{q}')
    sh['B1']=f'Q{q} input data (reconstructed from the Data tab of Q{q}_Analysis.xlsx)'
    for j,c in enumerate(['Period']+f,2): sh.cell(2,j,c)
    for i,row in enumerate(d[['Period']+f].itertuples(index=False),3):
        for j,v in enumerate(row,2):
            if pd.notna(v): sh.cell(i,j,v.item() if hasattr(v,'item') else v)
wb.save('data/MBA202_India_Macro_IB.xlsx')
