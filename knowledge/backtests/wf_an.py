import numpy as np,json,collections
from wf_grid import *
W=np.load('wf_returns.npy').astype(np.float64); G=json.load(open('wf_grid.json'))
YEAR=np.array([int(d[:4]) for d in DATES]); MONTH=np.array([d[:7] for d in DATES])
def cagr_dd(r):
    e=np.cumprod(1+r); y=len(e)/252; return e[-1]**(1/y)-1,(e/np.maximum.accumulate(e)-1).min()
def train_stats(a,b):
    seg=W[:,a:b]; e=np.cumprod(1+seg,axis=1); y=seg.shape[1]/252
    cg=e[:,-1]**(1/y)-1; dd=(e/np.maximum.accumulate(e,axis=1)-1).min(axis=1); return cg,dd
def monthly(r,a,b):
    ms=collections.OrderedDict()
    for i in range(a,b): ms[MONTH[i]]=ms.get(MONTH[i],1)*(1+r[i])
    return np.array([v-1 for v in ms.values()])
def report(name,r,a,b):
    cg,dd=cagr_dd(r[a:b]); m=monthly(r,a,b); yr=[np.prod(1+r[YEAR==y])-1 for y in sorted(set(YEAR[a:b]))]
    sh=r[a:b].mean()/r[a:b].std()*np.sqrt(252) if r[a:b].std()>0 else 0
    return dict(name=name,cagr=cg,mdd=dd,hit5=(m>=0.05).mean(),pos=(m>0).mean(),avg=m.mean(),worstm=m.min(),worsty=min(yr),sharpe=sh,calmar=cg/-dd if dd<0 else 0)
def line(s): return '%-52s cagr %5.1f%% mdd %6.1f%% cal %4.2f sh %4.2f | mo>=5%% %2.0f%% mo>0 %2.0f%% avg/mo %+.1f%% worst mo %+.0f%% worst yr %+.0f%%'%(s['name'],s['cagr']*100,s['mdd']*100,s['calmar'],s['sharpe'],s['hit5']*100,s['pos']*100,s['avg']*100,s['worstm']*100,s['worsty']*100)
years=list(range(2011,2027))
yi={y:(int(np.where(YEAR==y)[0][0]),int(np.where(YEAR==y)[0][-1])+1) for y in years}
def select(a,b,budget,K):
    cg,dd=train_stats(a,b); ok=dd>=-budget
    score=np.where(ok,cg,-9+dd)  # if none ok, least-bad drawdown
    order=np.argsort(-score)[:K]; return order
OOS_A=yi[2011][0]; OOS_B=T
res={}
print('Walk-forward: expanding training window from %s, test years 2011-2026 (%d years, %s to %s), 20y data incl. 2008 in training'%(DATES[TS],len(years),DATES[OOS_A],DATES[-1]))
for budget in (0.20,0.30,0.40,0.50):
    for K,lab in ((1,'single best'),(20,'top-20 ensemble')):
        r=np.zeros(T); chosen=[]
        for y in years:
            a,b=yi[y]; order=select(TS,a,budget,K); r[a:b]=W[order][:,a:b].mean(axis=0); chosen.append((y,[G[i] for i in order[:1]][0]))
        s=report(f'walk-forward, DD budget {int(budget*100)}%, {lab}',r,OOS_A,OOS_B); print(line(s)); res[(budget,K)]=(r,chosen,s)
print('\nBenchmarks over the same OOS span:')
bm={'SPY buy&hold':AR['SPY'],'QQQ buy&hold':AR['QQQ'],'TQQQ buy&hold':AR['TQQQ'],'UPRO buy&hold':AR['UPRO']}
for k,v in bm.items(): print(line(report(k,v,OOS_A,OOS_B)))
for nm,p in (('QQQ>200SMA hold QQQ (fixed)',['QQQ','QQQ',200,0,1.0,0,0,0]),('TQQQ when QQQ>200SMA (fixed)',['TQQQ','QQQ',200,0,1.0,0,0,0]),('TQQQ when QQQ>200, 50% size',['TQQQ','QQQ',200,0,0.5,0,0,0])): print(line(report(nm,W[G.index(p)],OOS_A,OOS_B)))
print('\nSelected parameter sets each test year (single best, DD budget 30%):')
for y,p in res[(0.30,1)][1]: print(' ',y,p)
print('\nBlock-bootstrap (monthly blocks of 6, 5000 draws) of walk-forward OOS monthly returns:')
for key in ((0.30,20),(0.40,20)):
    m=monthly(res[key][0],OOS_A,OOS_B); rng=np.random.default_rng(3); n=len(m); out=[]
    for _ in range(5000):
        idx=np.concatenate([np.arange(s,s+6)%n for s in rng.integers(0,n,n//6+1)])[:n]; x=m[idx]; out.append(np.prod(1+x)**(12/n)-1)
    out=np.array(out); print(' DD budget %d%% ensemble: OOS CAGR 5th/50th/95th pct %.1f%% / %.1f%% / %.1f%%; P(CAGR>0)=%.2f'%(key[0]*100,*(np.percentile(out,[5,50,95])*100),(out>0).mean()))
spy_m=monthly(AR['SPY'],OOS_A,OOS_B); print(' SPY same span monthly mean %+.2f%% (for reference)'%(spy_m.mean()*100))
np.save('wf_oos_030_20.npy',res[(0.30,20)][0]); np.save('wf_oos_040_20.npy',res[(0.40,20)][0])
