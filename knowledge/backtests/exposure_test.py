import json,collections,math
import numpy as np
from engine import *
LEVELS=[('L0 as programmed (1% risk)',dict(risk=0.01,notional=0.20,heat=0.05,sector_risk=0.02,max_pos=6,per_sector=2)),
 ('L1 live tier (2%)',dict(risk=0.02,notional=0.20,heat=0.05,sector_risk=0.02,max_pos=6,per_sector=2)),
 ('L2 (3%, 25% cap, heat 8%)',dict(risk=0.03,notional=0.25,heat=0.08,sector_risk=0.03,max_pos=8,per_sector=3)),
 ('L3 (5%, 33% cap, heat 12%)',dict(risk=0.05,notional=0.33,heat=0.12,sector_risk=0.05,max_pos=10,per_sector=3)),
 ('L4 (8%, 50% cap, heat 20%)',dict(risk=0.08,notional=0.50,heat=0.20,sector_risk=0.08,max_pos=12,per_sector=4))]
VARS={'as-programmed trend (regime gate)':(dict(),dict(trend_gate='regime',trail_mult=3)),
      'tuned trend (RSI25-65, SPY>200EMA gate, 4x trail)':(dict(lo=25,hi=65,k=1.0),dict(trend_gate='spy200',trail_mult=4))}
def ddstats(eq,a,b):
    e=eq[a:b]; pk=np.maximum.accumulate(e); dd=e/pk-1
    under=0;longest=0
    for x in dd:
        under=under+1 if x<-1e-9 else 0; longest=max(longest,under)
    yrs={}
    for y in sorted(set(d[:4] for d in DATES[a:b])):
        ii=[i for i in range(a,b) if DATES[i][:4]==y]; a0=max(ii[0]-1,a); yrs[y]=eq[ii[-1]]/eq[a0]-1
    worst_y=min(yrs.items(),key=lambda z:z[1])
    ulcer=math.sqrt(np.mean((dd*100)**2)); t10=(dd<-0.10).mean()
    # worst 21-day
    r21=e[21:]/e[:-21]-1
    return dict(mdd=dd.min(),longest=longest,worst_year=worst_y,ulcer=ulcer,t10=t10,w21=r21.min())
def run(uni,vname,lvl):
    sp,sm=VARS[vname]
    pb=sig_pullback(**sp); dc=sig_donchian()
    cd={}
    for kind,s in (('pb',pb),('dc',dc)):
        for t,l in build_cands([(kind,)+s],UNIV[uni]).items(): cd.setdefault(t,[]).extend(l)
    eq,ex,tr=sim(cd,trend_gate=sm['trend_gate'],trail_mult=sm['trail_mult'],**lvl)
    return eq,ex,tr
def line(nm,eq,ex,tr):
    m=metrics(eq,ex,tr,T0,T); d=ddstats(eq,T0,T)
    return '%-30s cagr %5.1f%% mdd %6.1f%% cal %4.2f sh %4.2f expo %3.0f%% n%5d | longest underwater %4dd, worst yr %s %+.0f%%, worst 21d %+.0f%%, time>10%%dd %2.0f%%'%(nm,m['cagr']*100,d['mdd']*100,m['calmar'],m['sharpe'],m['expo']*100,m['n'],d['longest'],d['worst_year'][0],d['worst_year'][1]*100,d['w21']*100,d['t10']*100),m,d
out={}
for uni,lab in (('new','NEW 40 unselected symbols'),('stocks','TUNING 17 hindsight symbols'),('old_new','ALL 57 stocks')):
    print('\n######',lab)
    for vname in VARS:
        print('  --',vname)
        for lname,lvl in LEVELS:
            eq,ex,tr=run(uni,vname,lvl); s,m,d=line(lname,eq,ex,tr); print('   ',s)
            out[(uni,vname,lname)]=(eq,m,d)
print('\n###### Benchmarks (100% invested)')
for s in ('SPY','QQQ'):
    e=C[SI[s],T0:T]; pk=np.maximum.accumulate(e); dd=e/pk-1; under=0;lg=0
    for x in dd: under=under+1 if x<-1e-9 else 0; lg=max(lg,under)
    print(s,'cagr %.1f%% mdd %.1f%% longest underwater %dd'%(((e[-1]/e[0])**(252/len(e))-1)*100,dd.min()*100,lg))
b=ew=None
idx=UNIV['new']; r=C[idx,T0+1:T]/C[idx,T0:T-1]-1; eqc=np.insert(np.cumprod(1+r.mean(axis=0)),0,1); pk=np.maximum.accumulate(eqc)
print('equal-weight NEW40 cagr %.1f%% mdd %.1f%%'%((eqc[-1]**(252/len(eqc))-1)*100,(eqc/pk-1).min()*100))
# drawdown episodes for the L3 / L4 tuned on NEW
for lname in ('L0 as programmed (1% risk)','L3 (5%, 33% cap, heat 12%)','L4 (8%, 50% cap, heat 20%)'):
    eq=out[('new','tuned trend (RSI25-65, SPY>200EMA gate, 4x trail)',lname)][0]; e=eq[T0:]; pk=np.maximum.accumulate(e); dd=e/pk-1; i=int(dd.argmin()); j=int(e[:i+1].argmax())
    print('worst drawdown episode (tuned, NEW,',lname,'):',DATES[T0+j],'->',DATES[T0+i],'%.1f%%'%(dd[i]*100),'; on $102 that is about $%.0f'%(102*-dd[i]))
