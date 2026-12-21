import json,collections,itertools,math,random
import numpy as np
from engine import *
P2=dict(z=1.5,r=15,k=1)           # P-0002 signal
BASE=dict(mr_gate='any',mr_ts=10) # P-0002 sim
def cands_for(uni,**kw):
    sp={**P2,**{k:v for k,v in kw.items() if k in('z','r','k')}}
    return build_cands([('mr',)+sig_mr(**sp)],UNIV[uni])
def summ(eq,ex,tr,a=T0,b=T):
    m=metrics(eq,ex,tr,a,b)
    if not m: return None
    t=[x for x in tr if a<=x[3]<b]; R=np.array([(x[5]-x[4])*x[6]/x[7] for x in t if x[7]>0])
    m['tstat']=float(R.mean()/(R.std(ddof=1)/math.sqrt(len(R)))) if len(R)>2 and R.std()>0 else 0
    m['hold']=float(np.mean([x[3]-x[2] for x in t])) if t else 0
    return m
def row(nm,m):
    if not m: return f'{nm:34s} n/a'
    return '%-34s cagr %5.1f%% mdd %6.1f%% sh %4.2f cal %4.2f n%4d win %2.0f%% avgR %5.2f t %4.1f pf %4.2f expo %2.0f%% hold %.1fd'%(nm,m['cagr']*100,m['mdd']*100,m['sharpe'],m['calmar'],m['n'],m['win']*100,m['avgR'],m['tstat'],m['pf'],m['expo']*100,m['hold'])
def ew_bh(uni,a,b):  # equal-weight buy&hold of universe, daily rebalanced
    idx=UNIV[uni]; r=C[idx,a+1:b]/C[idx,a:b-1]-1; eqc=np.cumprod(1+np.nanmean(r,axis=0)); eqc=np.insert(eqc,0,1.0)
    yrs=len(eqc)/252; return dict(cagr=eqc[-1]**(1/yrs)-1,mdd=(eqc/np.maximum.accumulate(eqc)-1).min(),calmar=(eqc[-1]**(1/yrs)-1)/-(eqc/np.maximum.accumulate(eqc)-1).min())
print('Data: %d symbols, window %s to %s'%(S,DATES[T0],DATES[-1]))
print('\n=== A. P-0002 vs alternatives, risk 1%, by universe (fixed params from the earlier tuning) ===')
for uni,lab in (('new','NEW symbols (40, never used for tuning)'),('stocks','TUNING symbols (17)'),('old_new','ALL stocks (57)')):
    cd=cands_for(uni); print('--',lab)
    for gate,nm in (('any','P-0002 (any regime)'),('nobear','no entries in SPY BEAR'),('range','as programmed (RANGE only)')):
        eq,ex,tr=sim(cd,mr_gate=gate,mr_ts=10); print(row(nm,summ(eq,ex,tr)))
    if uni!='old_new':
        b=ew_bh(uni,T0,T); print('%-34s cagr %5.1f%% mdd %6.1f%% cal %4.2f'%('equal-weight buy&hold',b['cagr']*100,b['mdd']*100,b['calmar']))
spy=bh('SPY',T0,T); print('%-34s cagr %5.1f%% mdd %6.1f%% cal %4.2f'%('SPY buy&hold',spy['cagr']*100,spy['mdd']*100,spy['cagr']/-spy['mdd']))
print('\n=== B. Different dates: NEW symbols, P-0002, by sub-period ===')
cd=cands_for('new'); eqN,exN,trN=sim(cd,**BASE)
def idx_of(d): return next(i for i,x in enumerate(DATES) if x>=d)
for a,b,lab in (('2016-12-01','2020-01-01','2016-12..2019'),('2020-01-01','2021-01-01','2020 (COVID)'),('2021-01-01','2023-01-01','2021-22'),('2023-01-01','2025-01-01','2023-24'),('2025-01-01','2026-12-19','2025-26')):
    print(row(lab,summ(eqN,exN,trN,idx_of(a),idx_of(b) if b<'2026-12-19' else T)))
print('year-by-year (NEW symbols, P-0002 | SPY):')
print(' '.join('%s %+5.1f%%/%+5.1f%%'%(y,(eqN[[i for i,d in enumerate(DATES) if d[:4]==y][-1]]/eqN[max([i for i,d in enumerate(DATES) if d[:4]==y][0]-1,T0)]-1)*100,(C[SI['SPY'],[i for i,d in enumerate(DATES) if d[:4]==y][-1]]/C[SI['SPY'],max([i for i,d in enumerate(DATES) if d[:4]==y][0]-1,T0)]-1)*100) for y in sorted(set(d[:4] for d in DATES[T0:]))))
print('\n=== C. Trades by SPY regime at signal (NEW symbols, P-0002) ===')
byreg=collections.defaultdict(list)
for x in trN:
    if x[7]>0: byreg[REGN[REG[x[2]-1]]].append((x[5]-x[4])*x[6]/x[7])
for k,v in sorted(byreg.items(),key=lambda z:-len(z[1])): print('  %-9s n %4d win %2.0f%% avgR %5.2f'%(k,len(v),100*np.mean([a>0 for a in v]),np.mean(v)))
print('\n=== D. Random-entry control (same universe/exits, same entries per day, 200 runs) ===')
E_=(C>EMA200)&(SLOPE5>=0)&np.isfinite(ATR)&np.isfinite(SMA20)
uni=np.array(UNIV['new']); nsig={t:len(l) for t,l in cd.items()}
rng=np.random.default_rng(7); res=[]
for run in range(200):
    rc={}
    for t,n in nsig.items():
        el=[s for s in uni if E_[s,t]]
        if not el: continue
        pick=rng.choice(el,size=min(n,len(el)),replace=False)
        rc[t]=[(float(rng.random()),int(s),float(L[s,t]-1*ATR[s,t]),'mr',float(SMA20[s,t])) for s in pick]
    eq,ex,tr=sim(rc,**BASE); m=summ(eq,ex,tr); res.append(m)
cg=np.array([m['cagr'] for m in res]); ar=np.array([m['avgR'] for m in res]); cl=np.array([m['calmar'] for m in res])
mP=summ(eqN,exN,trN)
print('random: cagr mean %.1f%% [p5 %.1f, p95 %.1f]; avgR mean %.2f [p95 %.2f]; calmar mean %.2f'%(cg.mean()*100,np.percentile(cg,5)*100,np.percentile(cg,95)*100,ar.mean(),np.percentile(ar,95),cl.mean()))
print('P-0002: cagr %.1f%% avgR %.2f calmar %.2f | share of random runs with cagr >= P-0002: %.3f, avgR >=: %.3f'%(mP['cagr']*100,mP['avgR'],mP['calmar'],(cg>=mP['cagr']).mean(),(ar>=mP['avgR']).mean()))
print('\n=== E. Robustness: neighbors of P-0002 on NEW symbols (any regime) ===')
rs=[]
for z,r,k,ts in itertools.product([1.25,1.5,1.75,2.0],[10,15,20],[1,1.5,2],[7,10,15]):
    c=cands_for('new',z=z,r=r,k=k); eq,ex,tr=sim(c,mr_gate='any',mr_ts=ts); m=summ(eq,ex,tr); rs.append((z,r,k,ts,m))
cg=np.array([x[4]['cagr'] for x in rs]); cl=np.array([x[4]['calmar'] for x in rs])
print('%d neighbors: cagr median %.1f%% [min %.1f, max %.1f]; share with cagr>0 %.2f; calmar median %.2f'%(len(rs),np.median(cg)*100,cg.min()*100,cg.max()*100,(cg>0).mean(),np.median(cl)))
best=max(rs,key=lambda x:x[4]['calmar']); worst=min(rs,key=lambda x:x[4]['calmar']); print('best neighbor',best[:4],'cal %.2f cagr %.1f%%; worst'%(best[4]['calmar'],best[4]['cagr']*100),worst[:4],'cal %.2f cagr %.1f%%'%(worst[4]['calmar'],worst[4]['cagr']*100))
print('\n=== F. Sizing, costs, delay (NEW symbols, P-0002) ===')
for rk in (0.01,0.02,0.03): eq,ex,tr=sim(cd,risk=rk,**BASE); print(row(f'risk {rk*100:.0f}%',summ(eq,ex,tr)))
for sl in (0.0,0.0005,0.001,0.002): eq,ex,tr=sim(cd,slip=sl,**BASE); print(row(f'slippage {sl*100:.2f}%/side',summ(eq,ex,tr)))
cd2={t+1:l for t,l in cd.items()}; eq,ex,tr=sim(cd2,**BASE); print(row('entry 1 day later',summ(eq,ex,tr)))
print('\n=== G. Market-stress veto (a PROXY for a bearish-news read, not news) ===')
spy=SI['SPY']; r5=C[spy]/np.concatenate([[np.nan]*5,C[spy][:-5]])-1
for thr in (None,-0.03,-0.05):
    c2={t:l for t,l in cd.items() if thr is None or not (r5[t]<thr)}
    eq,ex,tr=sim(c2,**BASE); print(row('veto if SPY 5d ret < %s'%('none' if thr is None else f'{thr*100:.0f}%'),summ(eq,ex,tr)))
c2={t:l for t,l in cd.items() if not (ADX[t]>25 and REG[t]==0)}; eq,ex,tr=sim(c2,**BASE); print(row('veto if BEAR and ADX>25',summ(eq,ex,tr)))
print('\n=== H. 12/14-12/18 2026: what P-0002 (NEW + tuning symbols) signalled ===')
cdo=cands_for('old_new')
for d in ('2026-12-14','2026-12-15','2026-12-16','2026-12-17','2026-12-18'):
    t=DATES.index(d); print(d,'SPY regime',REGN[REG[t]],'signals',[SYMS[s] for _,s,_,_,_ in sorted(cdo.get(t,[]),key=lambda x:-x[0])])
