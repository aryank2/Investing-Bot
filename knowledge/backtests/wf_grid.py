import numpy as np, itertools, json, time
from multiprocessing import Pool
from lg import *
# asset return series (3x use real after listing, synthetic (zero cost) before)
AR={}
AR['SPY']=R['SPY'].copy(); AR['QQQ']=R['QQQ'].copy(); AR['GLD']=R['GLD'].copy()
for nm,base in (('UPRO','SPY'),('TQQQ','QQQ')):
    s=3*R[base]; r=R[nm].copy(); m=np.isnan(r); r[m]=s[m]; AR[nm]=r
for k in AR: AR[k]=np.nan_to_num(AR[k])
def price(r): return np.cumprod(1+r)
PX={k:price(v) for k,v in AR.items()}
def sma(x,n):
    c=np.cumsum(np.insert(x,0,0)); o=np.full(len(x),np.nan); o[n-1:]=(c[n:]-c[:-n])/n; return o
SMA={(s,n):sma(PX[s],n) for s in ('SPY','QQQ','GLD') for n in (100,150,200,250)}
VOL20={k:np.array([np.nan]*20+[np.std(AR[k][i-19:i+1])*np.sqrt(252) for i in range(20,T)]) for k in AR}
ATRP={k:np.array([np.nan]*14+[np.mean(np.abs(AR[k][i-13:i+1]))*1.25 for i in range(14,T)]) for k in AR}
TS=int(np.where(np.array(DATES)>='2007-06-01')[0][0])+250
COSTS={'SPY':0.0005,'QQQ':0.0005,'UPRO':0.0010,'TQQQ':0.0010,'GLD':0.0005}
GLDON=PX['GLD']>SMA[('GLD',200)]
def strat(p):
    asset,sig,N,b,f,vt,k,d=p
    sm=SMA[(sig,N)]; px=PX[sig]
    w=np.zeros(T); wg=np.zeros(T); state=False; stopped=False; peak=0.0
    A=PX[asset]; atr=ATRP[asset]; vol=VOL20[asset]
    for t in range(TS-1,T):
        up=px[t]>sm[t]*(1+b); dn=px[t]<sm[t]*(1-b)
        if up: state=True
        elif dn: state=False; stopped=False
        on=state and not stopped
        if on and k>0:
            if w[t-1]==0: peak=A[t]
            peak=max(peak,A[t])
            if A[t]<peak*(1-k*atr[t]): stopped=True; on=False
        if on:
            ww=f if vt==0 else min(f,vt/vol[t]) if vol[t]>0 else f
            w[t]=ww
        elif d==1 and GLDON[t] and not state: wg[t]=f
    return w,wg
def run(p):
    asset=p[0]; w,wg=strat(p)
    pw=np.zeros(T); pw[1:]=w[:-1]; pg=np.zeros(T); pg[1:]=wg[:-1]
    r=pw*AR[asset]+pg*AR['GLD']-np.abs(np.diff(pw,prepend=0))*COSTS[asset]-np.abs(np.diff(pg,prepend=0))*COSTS['GLD']
    r[:TS]=0; return r.astype(np.float32)
GRID=list(itertools.product(['SPY','QQQ','UPRO','TQQQ'],['SPY','QQQ'],[100,150,200,250],[0,0.01,0.02],[0.33,0.5,0.75,1.0],[0,0.15,0.25],[0,3,5,8],[0,1]))
if __name__=='__main__':
    t=time.time(); print(len(GRID),'param sets; TS',DATES[TS],flush=True)
    with Pool(4) as pl: out=pl.map(run,GRID,chunksize=64)
    np.save('wf_returns.npy',np.stack(out)); json.dump([list(g) for g in GRID],open('wf_grid.json','w')); print('done',round(time.time()-t))
