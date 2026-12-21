import json,itertools,numpy as np
from engine import *
def line(nm,eq,ex,tr):
    f,a,b=metrics(eq,ex,tr,T0,T),metrics(eq,ex,tr,T0,TRAIN_END),metrics(eq,ex,tr,TRAIN_END,T)
    def s(m): return 'ret %6.1f%% cagr %5.1f%% mdd %6.1f%% sh %4.2f cal %4.2f n%4d win %2.0f%% avgR %5.2f pf %4.2f expo %2.0f%%'%(m['ret']*100,m['cagr']*100,m['mdd']*100,m['sharpe'],m['calmar'],m['n'],m['win']*100,m['avgR'],m['pf'],m['expo']*100) if m else 'n/a'
    print(f'{nm:28s} FULL {s(f)}\n{"":28s} TRAIN {s(a)}\n{"":28s} TEST  {s(b)}')
    return f
P=dict(pb=sig_pullback(),dc=sig_donchian(),mr=sig_mr())
def C_(kinds,uni='all'): return build_cands([(k,)+P[k] for k in kinds],UNIV[uni])
base=dict(trend_gate='regime',mr_gate='range',trail_mult=3.0,mr_ts=7)
print('=== BUY & HOLD (100% invested) ===')
for s in ('SPY','QQQ','GLD'):
    for nm,(a,b) in (('full',(T0,T)),('train',(T0,TRAIN_END)),('test',(TRAIN_END,T))):
        m=bh(s,a,b); print(s,nm,'ret %.0f%% cagr %.1f%% mdd %.1f%% calmar %.2f'%(m['ret']*100,m['cagr']*100,m['mdd']*100,m['cagr']/-m['mdd']))
print('\n=== AS PROGRAMMED, each strategy independently (1% risk, all universe, regime-gated) ===')
for k,nm in (('pb','Trend pullback'),('dc','Trend breakout'),('mr','Range mean-rev')):
    eq,ex,tr=sim(C_([k]),**base); line(nm,eq,ex,tr)
print('\n=== GLD overlay only (20% GLD while SPY regime BEAR) ===')
eq,ex,tr=sim({},gld=0.2,**base); line('BEAR overlay GLD 20%',eq,ex,tr)
print('BEAR days',int((REG[T0:]==0).sum()),'of',T-T0)
print('\n=== AS PROGRAMMED combined ===')
for kinds in (['pb','dc'],['pb','mr'],['dc','mr'],['pb','dc','mr']):
    eq,ex,tr=sim(C_(kinds),**base); line('+'.join(kinds),eq,ex,tr)
eq,ex,tr=sim(C_(['pb','dc','mr']),gld=0.2,**base); f=line('pb+dc+mr + GLD overlay',eq,ex,tr)
# by-year
yrs=sorted(set(d[:4] for d in DATES[T0:]))
print('year  strat   SPY')
for y in yrs:
    idx=[i for i,d in enumerate(DATES) if d[:4]==y and i>=T0]; a,b=idx[0],idx[-1]
    a0=max(a-1,T0); print(y,'%6.1f%% %6.1f%%'%((eq[b]/eq[a0]-1)*100,(C[SI['SPY'],b]/C[SI['SPY'],a0]-1)*100))
from collections import Counter
print('exit by kind:',Counter(x[0] for x in sim(C_(['pb','dc','mr']),gld=0.2,**base)[2]))
print('\n=== RISK TIER effect (as programmed combined + overlay) ===')
for rk in (0.01,0.02,0.03):
    eq,ex,tr=sim(C_(['pb','dc','mr']),gld=0.2,risk=rk,**base); line(f'risk {rk*100:.0f}%',eq,ex,tr)
print('\n=== SLIPPAGE sensitivity (combined as programmed) ===')
for sl in (0.0,0.0005,0.001,0.002):
    eq,ex,tr=sim(C_(['pb','dc','mr']),gld=0.2,slip=sl,**base); m=metrics(eq,ex,tr,T0,T); print('slip %.2f%%/side: cagr %.1f%% mdd %.1f%% cal %.2f'%(sl*100,m['cagr']*100,m['mdd']*100,m['calmar']))
