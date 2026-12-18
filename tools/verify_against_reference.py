"""Compare every cell of Results/Qn_Analysis.xlsx with a reference folder.
Usage: python tools/verify_against_reference.py <reference_folder>"""
import pandas as pd, numpy as np, sys
REF=sys.argv[1]
tot=0; bad=[]
for q in range(1,6):
    A=pd.read_excel(f'{REF}/Q{q}_Analysis.xlsx',sheet_name=None,header=None)
    B=pd.read_excel(f'Results/Q{q}_Analysis.xlsx',sheet_name=None,header=None)
    assert list(A)==list(B),(q,list(A),list(B))
    worst=0
    for s in A:
        a,b=A[s],B[s]
        if a.shape!=b.shape: bad.append((q,s,'shape',a.shape,b.shape)); continue
        for (i,j),x in np.ndenumerate(a.values):
            y=b.values[i,j]; tot+=1
            if pd.isna(x) and pd.isna(y): continue
            if isinstance(x,(int,float,np.number)) and isinstance(y,(int,float,np.number)) and not isinstance(x,bool):
                rel=abs(x-y)/max(1,abs(x)); worst=max(worst,rel)
                if rel>1e-9: bad.append((q,s,i,j,x,y))
            elif str(x)!=str(y): bad.append((q,s,i,j,x,y))
    print(f'Q{q}: {len(A)} sheets, max relative difference {worst:.2e}')
print('cells compared',tot,'mismatches',len(bad)); print(*bad[:15],sep='\n')
