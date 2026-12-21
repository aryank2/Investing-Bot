import numpy as np
from engine import *
from p3 import p3_cands
print('=== Which symbols can be bought as WHOLE shares (current prices, last close 2026-12-18) ===')
last={SYMS[i]:C[i,-1] for i in range(S)}
cands=[s for s in STOCKS+ETFS+['GLD','XLU','XLP']]
for eq in (102,250,500,1000,2500,5000,10000):
    cap=0.20*eq
    ok=[s for s in cands if last[s]<=cap]; ok_full=[s for s in cands if last[s]<=eq]
    print('account $%-6d 20%% cap=$%-6.0f: whole share fits in cap: %2d of %d watchlist names %s | fits only if 100%% of account: %d'%(eq,cap,len(ok),len(cands),ok[:6],len(ok_full)))
print('watchlist prices:',{s:round(last[s],0) for s in cands})
print('\n=== Whole-share mode backtest (P-0003, 71 unselected symbols, risk 2%, resting stop assumed) ===')
cd=p3_cands('nf')
for eq0 in (102,500,1000,2500,5000,10000,25000,100000):
    for whole in (False,True):
        e,x,t=sim(cd,trend_gate='spy200',trail_mult=4,risk=0.02,whole=whole,equity0=float(eq0)); m=metrics(e,x,t,T0,T)
        print('start $%-6d %-12s cagr %5.1f%% mdd %6.1f%% trades %4d expo %2.0f%%'%(eq0,'whole-share' if whole else 'fractional',m['cagr']*100,m['mdd']*100,m['n'],m['expo']*100))
