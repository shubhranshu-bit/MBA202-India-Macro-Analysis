"""MBA202 | India macroeconomic analysis — Q1 to Q5 in one file.

Run with Python 3.11+:
    python mba202_india_macro.py                      # all questions, default workbook
    python mba202_india_macro.py 1 3                  # only Q1 and Q3
    python mba202_india_macro.py --book path.xlsx 5   # another (recalculated) workbook

Default workbook: data/MBA202_India_Macro_IB.xlsx (falls back to a copy next to
this file). Each question writes Results/Qn_Analysis.xlsx and Results/Qn_Figures.pdf.

Q1  Growth, linear and HP trends, turning points and endpoint revisions
Q2  Consumption and investment models, elasticities and scenarios
Q3  Industrial gaps, Phillips curves, monetary rules and rate scenarios
Q4  Central government finances, debt dynamics and projections
Q5  Bank rates, credit, lag selection, holdout testing and durables outlook
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.signal import find_peaks
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

HERE = Path(__file__).resolve().parent
BOOK = HERE/'data'/'MBA202_India_Macro_IB.xlsx'
if not BOOK.exists(): BOOK = HERE/'MBA202_India_Macro_IB.xlsx'
OUT = HERE/'Results'

# =============================================================================
# Shared helpers (identical in every original Qn.py)
# =============================================================================
names = {
 1:'Y C I nominal_Y nominal_C nominal_I CPI IIP repo monthly_inflation_mean',
 2:'Y C I repo inflation real_rate gY gC gI',
 3:'CPI food IIP repo inflation food_inflation gIIP',
 4:'debt deficit interest revenue_exp capital_exp receipts nominal_Y Y fiscal_status GDP_status',
 5:'repo lending deposit credit IIP CPI gIIP inflation MCLR'}
def read(q):
    fields = names[q].split()
    d = pd.read_excel(BOOK, sheet_name=f'Q{q}',header=1,engine='openpyxl').iloc[:,1:len(fields)+2]
    d.columns=['Period']+fields
    d=d.set_index('Period')
    d=d.loc[d.index.astype(str).str.match(r'^20\d\d-\d\d(?: Q[1-4])?$')].copy()
    for c in fields:
        if not c.endswith('status'): d[c]=pd.to_numeric(d[c],errors='raise')
    assert d.index.is_unique
    return d

tables={}
N=None; pdf=None
def start(number):
    """Begin a question: fresh result tables, a new PDF, and that question's data."""
    global N,pdf,tables
    tables={}
    N=number
    OUT.mkdir(exist_ok=True)
    pdf=PdfPages(OUT/f'Q{N}_Figures.pdf')
    return read(N)
def finish(data,notes):
    pdf.close()
    tables['Data']=data
    tables['Notes']=pd.DataFrame({'Method and interpretation':notes})
    with pd.ExcelWriter(OUT/f'Q{N}_Analysis.xlsx',engine='xlsxwriter') as writer:
        book=writer.book
        fmt=book.add_format({'font_name':'Times New Roman','font_size':12,'num_format':'#,##0.000000;(#,##0.000000);0'})
        hdr=book.add_format({'font_name':'Times New Roman','font_size':12,'bold':True,'bottom':1})
        wrap=book.add_format({'text_wrap':True,'font_name':'Times New Roman','font_size':12,'valign':'vcenter'})
        for name,d in tables.items():
            d=pd.DataFrame(d).reset_index()
            sh=book.add_worksheet(name)
            sh.freeze_panes(2,2);sh.hide_gridlines(2);sh.set_column(0,0,3)
            sh.write_row(1,1,list(map(str,d.columns)),hdr)
            for j,c in enumerate(d,1):
                width=min(75,max(19,len(str(c))+4,max(map(len,d[c].astype(str)),default=0)+2))
                sh.set_column(j,j,110 if name=='Notes' and j==2 else width)
            for i,row in enumerate(d.itertuples(index=False,name=None),2):
                if name=='Notes': sh.set_row(i,48)
                for j,x in enumerate(row,1):
                    if pd.notna(x): sh.write(i,j,x,wrap if isinstance(x,str) else fmt)
            sh.write(len(d)+3,1,'Source',hdr)
            sh.write(len(d)+3,2,f'{BOOK.name} | Q{N} and referenced tabs. See Sources in input workbook.',wrap)
            sh.set_row(len(d)+3,60)
    print('Saved Q',N,'in',OUT)

def model(label,y,X):
    X=pd.DataFrame(X)
    z=pd.concat([y.rename('target'),X],axis=1).dropna()
    m=sm.OLS(z.target,sm.add_constant(z.iloc[:,1:],has_constant='add')).fit()
    tables[label]=pd.DataFrame({'estimate':m.params,'std_error':m.bse,'t':m.tvalues,'p':m.pvalues,
        'n':int(m.nobs),'R2':m.rsquared,'adj_R2':m.rsquared_adj,'RMSE':np.sqrt(np.mean(m.resid**2)),
        'Durbin_Watson':sm.stats.durbin_watson(m.resid),'resid_lag1':m.resid.autocorr()})
    tables[label+'_fit']=pd.DataFrame({'actual':z.target,'fitted':m.fittedvalues,'residual':m.resid})
    return m
def growth(x,k):return 100*(x/x.shift(k)-1)
def hp(x,weight):
    z=np.log(x.dropna())
    trend=sm.tsa.filters.hpfilter(z,lamb=weight)[1]
    return np.exp(trend),100*np.expm1(z-trend)
def trend(x):
    x=x.dropna()
    m=model('Log_trend',np.log(x),pd.DataFrame({'time':np.arange(len(x))},index=x.index))
    return np.exp(m.fittedvalues),100*np.expm1(m.resid),m.params.time
def plot(d,title,unit):
    fig,ax=plt.subplots(figsize=(11,5.7))
    t=np.arange(len(d))
    for name in d:ax.plot(t,d[name],label=name,lw=1.5)
    ticks=np.unique(np.linspace(0,len(d)-1,min(10,len(d)),dtype=int))
    ax.set_xticks(ticks,d.index[ticks].astype(str),rotation=30,ha='right')
    ax.set(title=title,ylabel=unit);ax.grid(axis='y',alpha=.25);ax.legend(fontsize=8,ncol=3)
    fig.tight_layout();pdf.savefig(fig);plt.close(fig)
def scatter(x,y,title):
    z=pd.concat([x,y],axis=1).dropna()
    fig,ax=plt.subplots(figsize=(8,5))
    ax.scatter(z.iloc[:,0],z.iloc[:,1],s=17)
    u=np.linspace(z.iloc[:,0].min(),z.iloc[:,0].max())
    ax.plot(u,np.polyval(np.polyfit(z.iloc[:,0],z.iloc[:,1],1),u),color='maroon')
    ax.set(xlabel=x.name+' (%)',ylabel=y.name+' (%)',title=title)
    fig.tight_layout();pdf.savefig(fig);plt.close(fig)

# =============================================================================
# Question 1 — Growth, trends, output gaps, turning points, endpoint revisions
# =============================================================================
def q1():
    d=start(1)
    d['deflator']=100*d.nominal_Y/d.Y
    for k in ['Y','nominal_Y','C','I','nominal_C','nominal_I','CPI','deflator','IIP']:
        d['g'+k]=growth(d[k],4)
    for k in ['C','I']:d[k+'_share']=100*d['nominal_'+k]/d.nominal_Y
    d['phase']=np.select([d.index<'2020-21',d.index<'2022-23'],['Pre','Pandemic'],'Post')
    g=[k for k in d if k.startswith('g')]
    for phase,x in [('Full',d),*d.groupby('phase')]:
        tables[phase]=x[g].agg(['count','mean','median','std','min','max']).T
    d['LT'],d['gap_LT'],b=trend(d.Y)
    tables['Trend_growth_pct']=pd.DataFrame({'quarterly':[100*np.expm1(b)],'annualised':[100*np.expm1(4*b)]})
    for w in [800,1600,3200]:d[f'HP{w}'],d[f'gap{w}']=hp(d.Y,w)
    x=d.gap1600
    d['cycle']=np.select([d.gY<0,(x<0)&(x.diff()>0),d.gY.diff()<0],['Contraction','Recovery','Slowdown'],'Expansion')
    points=sorted([(i,'Peak') for i in find_peaks(x,distance=3,prominence=3)[0]]+
                  [(i,'Trough') for i in find_peaks(-x,distance=3,prominence=3)[0]])
    rows=[]
    for (i,p),(j,t) in zip(points,points[1:]):
        if p==t:continue
        rows.append([d.index[i],p,d.index[j],t,j-i,x.iloc[j]-x.iloc[i],abs(x.iloc[j]-x.iloc[i]),
                     *[100*(d[k].iloc[j]/d[k].iloc[i]-1) for k in ['C','I']]])
    tables['Episodes']=pd.DataFrame(rows,columns='start type end end_type quarters change_pp amplitude_pp C_change_pct I_change_pct'.split())
    short=hp(d.Y.iloc[:-4],1600)[1].tail(4)
    tables['Endpoints']=pd.DataFrame({'short':short,'full':x.loc[short.index],'revision_pp':x.loc[short.index]-short})
    plot(d[['Y','LT','HP1600']],'Real GDP and trend estimates','INR crore')
    plot(d[['gap_LT','gap800','gap1600','gap3200']],'Output gap sensitivity','%')
    plot(d[['gY','gC','gI']],'Real year-on-year growth','%')
    finish(d,[f'Latest GDP growth {d.gY.iloc[-1]:.2f}%, HP gap {x.iloc[-1]:.2f}%. Compare both trends before committing capacity.',
     'Y, C and I are GDP, private consumption and fixed investment. Growth uses four quarters. CPI growth uses quarterly mean indices. Pandemic covers FY2020–21 and FY2021–22.',
     'Before FY2022–23 the workbook links series separately. Rebased nominal shares can differ from published shares. Unadjusted quarterly GDP contains seasonality. The gaps are proxies, not measured productive capacity.',
     'Cycle labels are descriptive. Negative annual growth takes precedence, followed by a rising negative gap and then decelerating growth. Turning points use 3 percentage points of prominence and three quarters of separation within each type.',
     'A new observation changes the two-sided HP trend near its endpoint. Compare revisions with gap sizes. Durables firms can phase orders, banks can stress-test repayments and infrastructure firms can stage financing.'])

# =============================================================================
# Question 2 — Consumption and investment: correlations, elasticities, scenarios
# =============================================================================
def q2():
    d=start(2)
    m=read(3)
    for c,k in [('repo','repo'),('inflation','inflation')]:
        d[c]=[m[k].iloc[i:i+3].mean() if m[k].iloc[i:i+3].count()==3 else np.nan for i in range(0,3*len(d),3)]
    d['real_rate']=d.repo-d.inflation
    for k in 'YCI':d['g'+k]=growth(d[k],4)
    g=d[['gY','gC','gI']].dropna()
    tables['Correlation']=g.corr()
    tables['Volatility']=pd.DataFrame({'std':g.std(),'relative':g.std()/g.gY.std()})
    s=pd.DataFrame({'GDP_pct':[-2,4,6,8]},index=['Contraction','Moderate','Baseline','Strong'])
    for k in 'CI':
        scatter(g.gY,g['g'+k],k+' growth against GDP growth')
        model(k+'_level',d[k],d.Y)
        model(k+'_diff',d[k].diff(),d.Y.diff())
        e=model(k+'_log',np.log(d[k]),np.log(d.Y)).params.Y
        r=model(k+'_growth',d['g'+k],d.gY)
        s[k+'_approx_pct']=e*s.GDP_pct
        s[k+'_growth_model']=r.params.const+r.params.gY*s.GDP_pct
    tables['Scenarios']=s
    model('Investment',d.gI,d[['gY','real_rate']])
    finish(d,['GDP, consumption and investment are quarterly real levels in INR crore. First differences use one quarter. Annual growth uses four quarters.',
    'Q3 monthly end rates and within-base annual CPI inflation are averaged over complete fiscal quarters. Rates are in percentage points.',
    'Level regressions can share trends. Check residual persistence and first differences. GDP differs from disposable income and contains both consumption and investment. Slopes are associations.',
    'Log slopes are elasticities. Growth regressions include intercepts and capture short-run movements. Use more cautious capacity commitments for the component with higher relative volatility.'])

# =============================================================================
# Question 3 — Industrial gaps, Phillips curves, monetary policy rules
# =============================================================================
def q3():
    d=start(3)
    # Workbook annual growth uses like-base index pairs even around the link.
    d['MA12']=d.IIP.rolling(12).mean()
    d['LT'],d['linear_gap'],_=trend(d.MA12)
    d['HP'],d['gap']=hp(d.MA12,129600)
    d['deviation']=d.inflation-4
    for k in ['inflation','repo','gap','deviation']:d[k+'_lag']=d[k].shift()
    plot(d[['gap','linear_gap']].dropna(),'Industrial production gaps on the 12-month average','%')
    p=d.dropna(subset=['gap','inflation','inflation_lag','food_inflation'])
    for j,cols in enumerate([['gap'],['inflation_lag','gap'],['inflation_lag','gap','food_inflation']],1):
        fit=model('Phillips'+str(j),p.inflation,p[cols])
    tables['Inflation_case']=pd.DataFrame({'forecast_pct':fit.predict([[1,5,2,7]])})
    scatter(p.gap,p.inflation,'Phillips model 1 on the common sample')
    u=d.dropna(subset=['repo','repo_lag','deviation','gap','gap_lag','deviation_lag']).copy()
    u['Taylor']=1.5+u.inflation+.5*(u.deviation+u.gap)
    s=pd.DataFrame([[5.5,2],[3,-2],[6.5,-1.5],[4.5,3],[4,0]],columns=['inflation','gap'],
     index=['Demand','Slowdown','Stagflation','Recovery','Stability'])
    s['repo_lag']=5.5;s['deviation']=s.inflation-4
    s['Taylor']=1.5+s.inflation+.5*(s.deviation+s.gap)
    lr=[]
    for j,cols in enumerate([['deviation','gap'],['repo_lag','deviation','gap'],['repo_lag','deviation_lag','gap_lag']],1):
        k='Rule'+str(j)
        fit=model(k,u.repo,u[cols]);u[k]=fit.fittedvalues
        if j<3:s[k]=fit.predict(sm.add_constant(s[cols],has_constant='add'))
        if j>1:
            rho=fit.params.repo_lag
            lr.append([k,rho,*[v/(1-rho) if abs(rho)<1 else np.nan for v in fit.params.iloc[-2:]]])
    tables['Long_run']=pd.DataFrame(lr,columns=['model','rho','inflation','gap'])
    curves=['Taylor','Rule1','Rule2','Rule3']
    tables['RMSE']=pd.DataFrame({'RMSE_pct':[(np.mean((u[k]-u.repo)**2))**.5 for k in curves]},index=curves)
    for k in curves[:3]:s[k+'_move_bp']=100*(s[k]-5.5)
    tables['Policy_cases']=s
    tables['Policy_paths']=u[['repo']+curves]
    plot(tables['Policy_paths'],'Actual and fitted policy rates','%')
    finish(d,['Monthly YoY rates come from Q3 using matched base years. The trailing 12-month IIP average reduces seasonality but delays turning points. HP allows trend growth to change. Industry excludes much of services.',
    'Phillips models share the food-available sample. Food is inside headline CPI, so its coefficient partly reflects arithmetic overlap. Lagged inflation captures persistence.',
    'Policy models use a separate common sample. A stable long-run inflation coefficient above one meets the Taylor principle. The calibrated rule assumes a 1.5% neutral real rate and a 4% target.',
    'Stagflation pits high prices against weak output. Scenario rates are conditional and exclude judgement, supply shocks and forecast revisions. Assess floating-rate refinancing at both scenario extremes.'])

# =============================================================================
# Question 4 — Central government finances and debt dynamics
# =============================================================================
def q4():
    d=start(4)
    d['b']=d.debt/d.nominal_Y
    d['pd']=(d.deficit-d.interest)/d.nominal_Y
    d['ps']=-d.pd
    for k in ['b','pd']:d[k+'_pct']=100*d[k]
    for k in ['deficit','capital_exp','revenue_exp']:d[k+'_pct']=100*d[k]/d.nominal_Y
    d['interest_receipts_pct']=100*d.interest/d.receipts
    d['capital_share_pct']=100*d.capital_exp/(d.revenue_exp+d.capital_exp)
    d['i']=d.interest/d.debt.shift()
    d['g']=growth(d.nominal_Y,1)/100
    d['real_growth_pct']=growth(d.Y,1)
    d['spread']=d.i-d.g
    d['lag_debt']=d.b.shift()
    d['snowball']=d.spread*d.lag_debt
    d['actual']=d.b.diff()
    d['exact']=d.snowball/(1+d.g)+d.pd
    d['linear']=d.snowball+d.pd
    for k in ['exact','linear']:d['residual_'+k]=d.actual-d[k]
    q=read(1);gap=hp(q.Y,1600)[1]
    d['annual_gap_pct']=gap.groupby(gap.index.str[:7]).mean()
    x=d.iloc[1:].copy()
    x['phase']=np.select([x.index<'2020-21',x.index<'2022-23'],['Pre','Pandemic'],'Post')
    ind=['b_pct','deficit_pct','pd_pct','capital_exp_pct','revenue_exp_pct','interest_receipts_pct','capital_share_pct']
    tables['Phase_means']=x.groupby('phase')[ind+['real_growth_pct','annual_gap_pct']].mean()
    plot(x[['b_pct']],'Central liabilities / GDP','%')
    plot(x[ind[1:5]],'Deficit and spending ratios','% of GDP')
    plot(x[ind[5:]],'Interest burden and capital share','%')
    plot(100*x[['snowball','pd','actual']],'Debt change and linear contributions','percentage points')
    st=[]
    for label,h in [('All',x),('Actuals',x[x.fiscal_status=='Actual'])]:
        model('Debt_'+label,h.actual,h[['snowball','pd']])
        m=model('Reaction_'+label,h.ps,h.lag_debt)
        A=1+h.i.mean()-h.g.mean()-m.params.lag_debt
        st.append([label,h.i.mean(),h.g.mean(),m.params.lag_debt,A,abs(A)<1])
    tables['Stability']=pd.DataFrame(st,columns='sample mean_i mean_g gamma A converges'.split())
    cases=pd.DataFrame([[7,10,2],[7,12,2],[9,8,2],[8,5,3],[7,9,0]],columns=['i','g','pd'],
     index=['Baseline','Growth','High rates','Slowdown','Consolidation'])/100
    cases['linear_change']=.8*(cases.i-cases.g)+cases.pd
    cases['stabilising_pd']=.8*(cases.g-cases.i)/(1+cases.g)
    cases['adjustment']=cases.pd-cases.stabilising_pd
    tables['Scenarios']=cases
    for k,ratio in [('Exact',(1+cases.i)/(1+cases.g)),('Linear',1+cases.i-cases.g)]:
        path=pd.DataFrame(index=range(6),columns=cases.index,dtype=float);path.loc[0]=.8
        for j in range(1,6):path.loc[j]=path.loc[j-1]*ratio+cases.pd
        tables[k]=100*path
        plot(100*path,k+' debt paths from 80% of GDP','% of GDP')
    tables['Exact_minus_linear_pp']=tables['Exact']-tables['Linear']
    finish(d,['Central government only. FY2010–11 supplies opening values. FY2025–26 uses revised fiscal estimates and first advance GDP. Actuals exclude this row. See Q4 for GDP vintage.',
    'Debt equations use decimals. Positive pd denotes a deficit. The exact residual includes stock-flow effects. The linear residual also includes approximation error.',
    'Compare deficit changes with Q1 annual mean gaps. Automatic stabilisers complicate attribution. Regression benchmark is 0, 1, 1. Few data points and accounting identities limit causal claims.',
    'Positive adjustment requires a smaller primary deficit. Growth lowers the debt ratio for given borrowing costs. Fiscal tightening may reduce short-run demand, especially if capital spending is cut.'])

# =============================================================================
# Question 5 — Bank rates, credit, lag selection, holdout test, durables outlook
# =============================================================================
def q5():
    d=start(5)
    rates=['repo','lending','deposit']
    for k in rates:d['D_'+k]=d[k].diff()
    d['gCredit']=growth(d.credit,12)
    d['Lending_lag']=d.lending.shift()
    d['IIP_lag']=d.gIIP.shift()
    series=['IIP','gIIP','inflation','credit','gCredit']+rates+['D_'+k for k in rates]
    stats=d[series].agg(['count','mean','std','min','max']).T
    for j in (1,2):stats['AC'+str(j)]=[d[k].autocorr(j) for k in series]
    tables['Statistics']=stats
    tables['Moving_averages']=d[series].rolling(12).mean()
    for k in ['credit','IIP','inflation',*rates]:
        plot(pd.DataFrame({k:d[k],'12-month mean':tables['Moving_averages'][k]}).dropna(),k,'INR crore' if k=='credit' else 'Index' if k=='IIP' else '%')
    for k in rates[1:]:model(k,d['D_'+k],d.D_repo)
    for lag in (1,2):d[f'D_repo_{lag}']=d.D_repo.shift(lag)
    pt=model('Distributed',d.D_lending,d[['D_repo','D_repo_1','D_repo_2']])
    r=pt.params.iloc[1:]
    tables['Cut_50bp']=pd.DataFrame({'beta':r,'increment_bp':-50*r,'cumulative_beta':r.cumsum(),'cumulative_bp':-50*r.cumsum()})
    rows=[]
    for a,b in [('2022-04','2023-02'),('2025-01','2025-12')]:
        change=100*(d.loc[b,rates]-d.loc[a,rates])
        rows.append([a,b,*change,change.repo*r.sum()])
    tables['Episodes_bp']=pd.DataFrame(rows,columns=['from','to',*rates,'three_month_equivalent'])
    model('Credit',d.gCredit,d[['Lending_lag','IIP_lag']])
    # Last twelve observed targets. No target in this block enters feature selection.
    cut=d.gIIP.dropna().index[-12]
    features=[]
    for k in ['gCredit','D_repo']:
        for lag in [0,1,3,6]:
            col=f'{k}_lag{lag}';features.append(col);d[col]=d[k].shift(lag)
    train=d.loc[d.index<cut,['gIIP']+features].dropna()
    cors=train[features].corrwith(train.gIIP)
    tables['Train_correlations']=cors.to_frame('corr')
    best=cors[~cors.index.str.endswith('lag0')].abs().idxmax()
    fit=model('Prediction',train.gIIP,train[[best]])
    test=d.loc[d.index>=cut,['gIIP',best,'IIP_lag']].dropna(subset=['gIIP']).copy()
    assert len(test)==12 and not test.isna().any().any()
    test['prediction']=fit.params.const+fit.params[best]*test[best]
    tables['Holdout']=test
    err=test[['prediction','IIP_lag']].sub(test.gIIP,axis=0)
    tables['Errors']=pd.DataFrame({'MAE':err.abs().mean(),'RMSE':np.sqrt(err.pow(2).mean())})
    plot(test[['gIIP','prediction','IIP_lag']],'Out-of-sample industrial growth','%')
    # Q5(d) uses the same Q1–Q4 methods and the input tabs directly.
    a,b,c,f=[read(i) for i in range(1,5)]
    gap=hp(a.Y,1600)[1].iloc[-1]
    c['gap']=hp(c.IIP.rolling(12).mean(),129600)[1]
    c['prev']=c.inflation.shift();c['deviation']=c.inflation-4;c['last']=c.repo.shift()
    p=c.dropna(subset=['prev','inflation','gap','food_inflation'])
    rho=model('Outlook_Phillips',p.inflation,p[['prev','gap','food_inflation']]).params.prev
    u=c.dropna(subset=['deviation','gap','last','repo']).iloc[1:]
    policy=model('Outlook_rule',u.repo,u[['last','deviation','gap']])
    v=b[['gY','gC','gI']].dropna().std()
    debt=100*f.debt.iloc[-2]/f.nominal_Y.iloc[-2]
    s=pd.DataFrame([[6,4,0],[8,3.5,1.5],[3,6,-2]],index=['Baseline','Optimistic','Pessimistic'],columns=['GDP_pct','inflation_pct','IIP_gap_pct'])
    s['conditional_repo_pct']=policy.predict(pd.DataFrame({'const':1.,'last':c.repo.iloc[-1],'deviation':s.inflation_pct-4,'gap':s.IIP_gap_pct}))
    s['demand_growth_assumption_pct']=[6,10,0]
    s['action']=['Phase equipment purchases, replenish to orders, ladder funding.','Add shifts, stock fast sellers and secure capacity options.','Freeze discretionary expansion, reduce slow inventory and fix borrowing costs.']
    tables['Durables_outlook']=s
    finish(d,[f'SBI base and small-balance savings rates are bank proxies. Deposit rates change infrequently. Three-month lending pass-through is {r.sum():.3f}. Each increment excludes the intercept.',
    f'Selected {best} using data before {cut}. Zero lag is diagnostic only. Forecasts use observed lagged values, assume availability and ignore publication delays. Compare holdout errors before relying on this indicator.',
    f'Consumer durables, next 12 months. Latest GDP growth {b.gY.iloc[-1]:.2f}%, HP gap {gap:.2f}%. Quarterly seasonality cautions against extrapolating the gap. Consumption and investment relative volatilities are {v.gC/v.gY:.2f} and {v.gI/v.gY:.2f}.',
    f'Phillips persistence {rho:.2f}. Latest CPI inflation {c.inflation.iloc[-1]:.2f}%. Compare scenario policy rates with the latest {c.repo.iloc[-1]:.2f}% repo. Food shocks may reduce discretionary purchasing power.',
    f'FY2024–25 central liabilities were {debt:.2f}% of GDP. Fiscal consolidation could slow orders if it affects infrastructure spending. Higher utilisation supports margins in the upside. Input inflation and expensive instalment finance threaten downside profitability.',
    'GDP, inflation, industrial gaps and demand in the outlook are assumptions. Policy rates are one-step conditional indications, not twelve-month forecasts. Credit includes the July 2023 merger.'])

QUESTIONS={1:q1,2:q2,3:q3,4:q4,5:q5}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='MBA202 India macro analysis, Q1–Q5')
    ap.add_argument('questions',nargs='*',type=int,choices=sorted(QUESTIONS),help='questions to run (default: all)')
    ap.add_argument('--book',type=Path,help='path to a recalculated copy of the input workbook')
    args=ap.parse_args()
    if args.book: BOOK=args.book
    for q in args.questions or sorted(QUESTIONS): QUESTIONS[q]()
