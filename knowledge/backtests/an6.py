import json,collections
exec(open('an5.py').read().split("print('trades by kind'")[0])
pnl=sum((x[5]-x[4])*x[6] for x in tr); print('reconcile: eq-1e5 =',round(eq[-1]-1e5,2),' sum pnl =',round(pnl,2))
# 2018 contributors
c=collections.defaultdict(float)
for x in tr:
    if DATES[x[3]].startswith('2018'): c[(x[0],SYMS[x[1]])]+=(x[5]-x[4])*x[6]
print('2018 top contributors',sorted(c.items(),key=lambda z:-z[1])[:8]); print('2018 by kind',{k:round(sum(v for (kk,_),v in c.items() if kk==k)) for k in ('pb','dc','mr')})
# delayed entry test
cd2={t+1:l for t,l in cd.items()}
eq2,ex2,tr2=sim(cd2,trend_gate=tg,trail_mult=tm,mr_gate=mrg,mr_ts=mrts,gld=ch['gld'],risk=0.01)
for nm,(a,b) in (('FULL',(T0,T)),('TEST',(TRAIN_END,T))):
    m=metrics(eq,ex,tr,a,b);m2=metrics(eq2,ex2,tr2,a,b);print(nm,'normal cagr %.1f%% | entry delayed 1 more day cagr %.1f%%'%(m['cagr']*100,m2['cagr']*100))
# fraction of equity gain from leveraged ETFs / semis
lv=sum((x[5]-x[4])*x[6] for x in tr if SYMS[x[1]] in LEV); print('P&L from leveraged ETFs',round(lv),'of total',round(pnl))
byS=collections.defaultdict(float)
for x in tr: byS[SYMS[x[1]]]+=(x[5]-x[4])*x[6]
print('top symbols by pnl',sorted(byS.items(),key=lambda z:-z[1])[:6],'worst',sorted(byS.items(),key=lambda z:z[1])[:3])
