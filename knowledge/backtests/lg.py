import json,numpy as np
D=json.load(open('long.json'))
DATES=[b[0] for b in D['SPY']]; T=len(DATES); idx={d:i for i,d in enumerate(DATES)}
def col(s,k):
    a=np.full(T,np.nan)
    for b in D[s]:
        if b[0] in idx: a[idx[b[0]]]=b[k]
    return a
CL={s:col(s,4) for s in D}; HI={s:col(s,2) for s in D}; LO={s:col(s,3) for s in D}
def rets(x): r=np.full(T,np.nan); r[1:]=x[1:]/x[:-1]-1; return r
R={s:rets(CL[s]) for s in CL}
def synth(base,lev,cost_annual):
    r=lev*R[base]-cost_annual/252; return r
def calibrate(name,base,lev,a,b):
    real=R[name][a:b]; best=None
    for c in np.arange(0.0,0.08,0.0025):
        s=synth(base,lev,c)[a:b]; err=abs(np.sum(np.log1p(real))-np.sum(np.log1p(s)))
        if best is None or err<best[0]: best=(err,c)
    return best
if __name__=='__main__':
    print(DATES[0],DATES[-1],T)
    for name,base,lev in (('TQQQ','QQQ',3),('UPRO','SPY',3),('SOXL','SMH',3)):
        a=int(np.where(~np.isnan(CL[name]))[0][0])+1; b=a+756
        e,c=calibrate(name,base,lev,a,b); print(name,'listed',DATES[a-1],'calibrated annual cost %.2f%% (3 yrs)'%(c*100),'first-3yr cumulative real %.0f%% synth %.0f%%'%((np.prod(1+R[name][a:b])-1)*100,(np.prod(1+synth(base,lev,c)[a:b])-1)*100))
        # also check later 3y window with same cost
        a2=b; b2=b+756; s=synth(base,lev,c)[a2:b2]; print('   next 3yr real %.0f%% synth(same cost) %.0f%%'%((np.prod(1+R[name][a2:b2])-1)*100,(np.prod(1+s)-1)*100))
