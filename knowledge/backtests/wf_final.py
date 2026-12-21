import numpy as np,json
from wf_grid import *
W=np.load('wf_returns.npy').astype(np.float64); G=json.load(open('wf_grid.json'))
YEAR=np.array([int(d[:4]) for d in DATES])
def st(r,a=TS,b=T):
    e=np.cumprod(1+r[a:b]); y=(b-a)/252; return e[-1]**(1/y)-1,(e/np.maximum.accumulate(e)-1).min()
def get(asset,sig,N,b,f,vt,k,d): return W[G.index([asset,sig,N,b,f,vt,k,d])]
print('PLATEAU: TQQQ held when QQQ > SMA(N); cells = CAGR / max drawdown, full 2008-06..2026-12 (synthetic 3x before listing)')
print('        f=0.33        f=0.50        f=0.75        f=1.00')
for N in (100,150,200,250):
    print('N=%3d '%N+'  '.join('%5.1f%%/%5.1f%%'%tuple(x*100 for x in st(get('TQQQ','QQQ',N,0,f,0,0,0))) for f in (0.33,0.5,0.75,1.0)))
print('\nSIGNAL ASSET (N=200,f=0.5):  QQQ signal %s | SPY signal %s'%(['%.1f%%/%.1f%%'%tuple(x*100 for x in st(get('TQQQ','QQQ',200,0,0.5,0,0,0)))][0],['%.1f%%/%.1f%%'%tuple(x*100 for x in st(get('TQQQ','SPY',200,0,0.5,0,0,0)))][0]))
print('\nBAND / STOP / VOL-TARGET (TQQQ, QQQ>200, f=0.5): CAGR/maxDD')
for b in (0,0.01,0.02): print(' band %.0f%%: %.1f%%/%.1f%%'%(b*100,*[x*100 for x in st(get('TQQQ','QQQ',200,b,0.5,0,0,0))]))
for k in (0,3,5,8): print(' chandelier stop k=%d: %.1f%%/%.1f%%'%(k,*[x*100 for x in st(get('TQQQ','QQQ',200,0,0.5,0,k,0))]))
for vt in (0,0.15,0.25): print(' vol target %s: %.1f%%/%.1f%%'%(vt or 'none',*[x*100 for x in st(get('TQQQ','QQQ',200,0,1.0,vt,0,0))]))
print(' GLD when trend off: %.1f%%/%.1f%%'%(*[x*100 for x in st(get('TQQQ','QQQ',200,0,0.5,0,0,1))],))
print('\nEPISODES (strategy TQQQ@50% when QQQ>200SMA vs QQQ buy&hold vs TQQQ buy&hold): return over window')
r=get('TQQQ','QQQ',200,0,0.5,0,0,0)
for nm,a,b in (('2008-09..2009-03 crash','2008-09-01','2009-03-09'),('2011-07..2011-10','2011-07-01','2011-10-04'),('2015-08..2016-02','2015-08-01','2016-02-11'),('2018-09..2018-12','2018-09-20','2018-12-24'),('2020-02..2020-03 COVID','2020-02-19','2020-03-23'),('2022 bear (Jan-Oct)','2022-01-03','2022-10-14'),('2025-26 recent','2025-01-01','2026-12-18')):
    ia=int(np.where(np.array(DATES)>=a)[0][0]); ib=int(np.where(np.array(DATES)>=b)[0][0])
    f=lambda x:(np.prod(1+x[ia:ib])-1)*100
    print(' %-24s strat %+6.1f%% | QQQ %+6.1f%% | TQQQ %+6.1f%%'%(nm,f(r),f(AR['QQQ']),f(AR['TQQQ'])))
print('\nCOST STRESS (strategy 50%% TQQQ): extra 0.1%%/0.3%% per trade-side and 3x drag +3%%/yr')
base=get('TQQQ','QQQ',200,0,0.5,0,0,0)
w=np.zeros(T); 
for slip in (0,0.001,0.003):
    # approximate: count weight changes
    pos=(base!=0)
    chg=np.abs(np.diff(pos.astype(float),prepend=0))*0.5
    rr=base-chg*slip-pos*(0.03/252)*0.5*(1 if slip else 0)
    print(' extra slip %.1f%%: %.1f%%/%.1f%%'%(slip*100,*[x*100 for x in st(rr)]))
print('trades (entries) over 18.5y:',int((np.diff((base!=0).astype(int))==1).sum()))
print('\nDecade check, strategy 50%% TQQQ (QQQ>200): CAGR by period')
for a,b in (('2008-06-01','2013-01-01'),('2013-01-01','2018-01-01'),('2018-01-01','2023-01-01'),('2023-01-01','2026-12-19')):
    ia=int(np.where(np.array(DATES)>=a)[0][0]); ib=int(np.where(np.array(DATES)>=b)[0][0]) if b<'2026-12-19' else T
    c,d=st(base,ia,ib); cq,dq=st(AR['QQQ'],ia,ib); print(' %s..%s strat %5.1f%%/%5.1f%% | QQQ B&H %5.1f%%/%5.1f%%'%(a[:7],b[:7],c*100,d*100,cq*100,dq*100))
