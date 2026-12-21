import numpy as np, math, collections
from engine import *
I=lambda s:SI[s]
ret=np.zeros_like(C); ret[:,1:]=C[:,1:]/C[:,:-1]-1
SMA200=rolling_mean(C,200)
COST=0.0005
MONTH=np.array([d[:7] for d in DATES])
def run(weights):  # weights[S,T] = target weight decided at close t, earned from t+1
    w=np.nan_to_num(weights); pw=np.zeros_like(w); pw[:,1:]=w[:,:-1]
    gross=(pw*ret).sum(0); turn=np.abs(np.diff(pw,axis=1,prepend=0)).sum(0)
    r=gross-turn*COST; r[:T0]=0
    return r
def stats(r,name):
    e=np.cumprod(1+r[T0:]); yrs=len(e)/252; cg=e[-1]**(1/yrs)-1; pk=np.maximum.accumulate(e); dd=(e/pk-1).min()
    ms=collections.OrderedDict()
    for i in range(T0,T): ms[MONTH[i]]=ms.get(MONTH[i],1)*(1+r[i])
    m=np.array([v-1 for v in ms.values()]); m=m[1:-1] if len(m)>3 else m
    streak=0;ls=0
    for v in m:
        streak=streak+1 if v<0 else 0; ls=max(ls,streak)
    yr={}
    for i in range(T0,T): yr[DATES[i][:4]]=yr.get(DATES[i][:4],1)*(1+r[i])
    return dict(name=name,cagr=cg,mdd=dd,hit5=(m>=0.05).mean(),pos=(m>0).mean(),avg=m.mean(),med=np.median(m),worst=m.min(),best=m.max(),n=len(m),lstreak=ls,eq=e,yr=yr,dd10=(e/pk<0.9).mean())
def line(s): return '%-46s cagr %5.1f%% mdd %6.1f%% | months>=5%%: %2.0f%% | months>0: %2.0f%% | avg %+.1f%% worst %+.0f%% | worst yr %+.0f%% | days >10%% under: %2.0f%%'%(s['name'],s['cagr']*100,s['mdd']*100,s['hit5']*100,s['pos']*100,s['avg']*100,s['worst']*100,min(v-1 for v in s['yr'].values())*100,s['dd10']*100)
def w1(sym,cond=None):
    w=np.zeros((S,T)); i=I(sym); w[i]=1.0 if cond is None else cond.astype(float); return w
res=[]
spy,qq,tq,up,sx,sm=I('SPY'),I('QQQ'),I('TQQQ'),I('UPRO'),I('SOXL'),I('SMH')
abv=lambda i:(C[i]>EMA200[i])
res.append(stats(run(w1('SPY')),'SPY buy and hold'))
res.append(stats(run(w1('QQQ')),'QQQ buy and hold'))
res.append(stats(run(w1('TQQQ')),'TQQQ (3x Nasdaq) buy and hold'))
res.append(stats(run(w1('UPRO')),'UPRO (3x S&P) buy and hold'))
res.append(stats(run(w1('SOXL')),'SOXL (3x semis) buy and hold'))
res.append(stats(run(w1('QQQ',abv(qq))),'QQQ when QQQ>200EMA else cash'))
res.append(stats(run(w1('TQQQ',abv(qq))),'TQQQ when QQQ>200EMA else cash'))
res.append(stats(run(w1('UPRO',abv(spy))),'UPRO when SPY>200EMA else cash'))
res.append(stats(run(w1('SOXL',abv(sm))),'SOXL when SMH>200EMA else cash'))
# leveraged rotation: best 3m return among TQQQ/UPRO/SOXL when SPY>200EMA
def rot(universe,k,look,gate,hold_days=21):
    w=np.zeros((S,T)); cur=None
    for t in range(T0-1,T):
        if (t-T0+1)%hold_days==0 or cur is None:
            if not gate[t]: cur=np.zeros(S)
            else:
                sc=np.array([C[i,t]/C[i,t-look]-1 if C[i,t]>EMA200[i,t] else -9 for i in universe]); order=np.argsort(-sc)[:k]
                cur=np.zeros(S)
                for j in order:
                    if sc[j]>0: cur[universe[j]]=1.0/k
        w[:,t]=cur
    return w
LEV=[tq,up,sx]
res.append(stats(run(rot(LEV,1,63,abv(spy))),'best-3m of TQQQ/UPRO/SOXL, monthly, SPY>200EMA'))
res.append(stats(run(rot(LEV,2,63,abv(spy))),'top-2 of TQQQ/UPRO/SOXL, monthly, SPY>200EMA'))
# unleveraged stock momentum on UNSELECTED 71 and on the 17 hindsight
for uni,lab in (('nf','71 unselected stocks'),('stocks','17 hindsight stocks')):
    u=UNIV[uni]
    for k in (5,):
        res.append(stats(run(rot(u,k,126,abv(spy))),f'top-{k} 6m momentum of {lab}, monthly, SPY>200EMA'))
        res.append(stats(run(rot(u,k,126,np.ones(T,bool))),f'top-{k} 6m momentum of {lab}, monthly, no market gate'))
print('Full period %s to %s; costs 5bp per unit traded; months counted: %d'%(DATES[T0],DATES[-1],res[0]['n']))
for s in res: print(line(s))
print('\n5%/month compounded =',round((1.05**12-1)*100),'% per year; $102 would become $%.0f after 1 yr, $%.0f after 3 yrs, $%.0f after 5 yrs'%(102*1.05**12,102*1.05**36,102*1.05**60))
print('Best monthly hit rate of any strategy tested: %.0f%% of months >= +5%% (%s)'%(max(s['hit5'] for s in res)*100,max(res,key=lambda s:s['hit5'])['name']))
import json; json.dump([{k:v for k,v in s.items() if k not in('eq','yr')} for s in res],open('simple_results.json','w'),default=float)
