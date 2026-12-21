import json,itertools,math,collections
import numpy as np
from engine import *
RISK=0.02
def sub_idx(d): return next(i for i,x in enumerate(DATES) if x>=d)
PER=[('2016-12..2019','2016-12-01','2020-01-01'),('2020','2020-01-01','2021-01-01'),('2021-22','2021-01-01','2023-01-01'),('2023-24','2023-01-01','2025-01-01'),('2025-26','2025-01-01','2027-01-01')]
def per(eq,ex,tr,a,b): 
    return metrics(eq,ex,tr,max(sub_idx(a),T0),min(sub_idx(b) if b<'2027' else T,T))
def p3_cands(uni,lo=25,hi=65,k=1.0,sw=10,tol=0.02,N=55,vm=1.5,dk=1.0):
    cd={}
    for kind,s in (('pb',sig_pullback(tol=tol,lo=lo,hi=hi,k=k,sw=sw)),('dc',sig_donchian(N=N,vm=vm,k=dk))):
        for t,l in build_cands([(kind,)+s],UNIV[uni]).items(): cd.setdefault(t,[]).extend(l)
    return cd
def run_p3(uni,trail=4,risk=RISK,slip=0.0005,delay=0,**kw):
    cd=p3_cands(uni,**kw)
    if delay: cd={t+delay:l for t,l in cd.items()}
    return sim(cd,trend_gate='spy200',trail_mult=trail,risk=risk,slip=slip)
def run_prog(uni,risk=RISK,slip=0.0005):
    cd={}
    for kind,s in (('pb',sig_pullback()),('dc',sig_donchian()),('mr',sig_mr())):
        for t,l in build_cands([(kind,)+s],UNIV[uni]).items(): cd.setdefault(t,[]).extend(l)
    return sim(cd,trend_gate='regime',mr_gate='range',trail_mult=3.0,mr_ts=7,gld=0.2,risk=risk,slip=slip)
def R(m): return 'cagr %5.1f%% mdd %6.1f%% cal %4.2f sh %4.2f n%5d avgR %5.2f pf %4.2f expo %2.0f%%'%(m['cagr']*100,m['mdd']*100,m['calmar'],m['sharpe'],m['n'],m['avgR'],m['pf'],m['expo']*100) if m else 'n/a'
def ewbh(uni,a=T0,b=T):
    idx=UNIV[uni]; r=C[idx,a+1:b]/C[idx,a:b-1]-1; e=np.insert(np.cumprod(1+np.nanmean(r,axis=0)),0,1); pk=np.maximum.accumulate(e)
    cg=e[-1]**(252/len(e))-1; dd=(e/pk-1).min(); return dict(cagr=cg,mdd=dd,calmar=cg/-dd)
def spy_timing():
    i=SI['SPY']; r=C[i,T0+1:T]/C[i,T0:T-1]-1; on=(C[i,T0:T-1]>EMA200[i,T0:T-1]); e=np.insert(np.cumprod(1+r*on),0,1); pk=np.maximum.accumulate(e)
    cg=e[-1]**(252/len(e))-1; dd=(e/pk-1).min(); return dict(cagr=cg,mdd=dd,calmar=cg/-dd)
if __name__=='__main__':
    res={}
    for uni,lab in (('fresh','FRESH 31 symbols (the pre-registered test)'),('new','NEW 40 (seen before, not tuned)'),('stocks','TUNING 17 (in-sample)'),('all88','ALL 88 pooled')):
        print('\n######',lab)
        e1,x1,t1=run_p3(uni); e0,x0,t0=run_prog(uni)
        m1,m0=metrics(e1,x1,t1,T0,T),metrics(e0,x0,t0,T0,T)
        print(' P-0003         FULL',R(m1)); print(' as programmed  FULL',R(m0))
        h1,h0=metrics(e1,x1,t1,sub_idx('2023-01-01'),T),metrics(e0,x0,t0,sub_idx('2023-01-01'),T)
        print(' P-0003         HOLDOUT 2023+',R(h1)); print(' as programmed  HOLDOUT 2023+',R(h0))
        b=ewbh(uni); sp=bh('SPY',T0,T); st=spy_timing()
        print(' equal-weight buy&hold cagr %.1f%% mdd %.1f%% cal %.2f | SPY B&H cagr %.1f%% mdd %.1f%% | SPY>200EMA timing cagr %.1f%% mdd %.1f%% cal %.2f'%(b['cagr']*100,b['mdd']*100,b['calmar'],sp['cagr']*100,sp['mdd']*100,st['cagr']*100,st['mdd']*100,st['calmar']))
        pos=0
        for nm,a,bb in PER:
            p1,p0=per(e1,x1,t1,a,bb),per(e0,x0,t0,a,bb); pos+= p1['cagr']>0
            print('   %-14s P-0003 cagr %5.1f%% mdd %6.1f%% | prog cagr %5.1f%% mdd %6.1f%% | EW B&H n/a'%(nm,p1['cagr']*100,p1['mdd']*100,p0['cagr']*100,p0['mdd']*100))
        print('   sub-periods positive for P-0003: %d of 5'%pos)
        res[uni]=dict(m1=m1,m0=m0,h1=h1,h0=h0,b=b,pos=pos)
    print('\n######## criteria 5: neighbors on FRESH (RSI band x trail x tol x stop k x breakout N)')
    rs=[]
    for (lo,hi),tr_,tol,k,N in itertools.product([(25,65),(30,60),(35,55)],[3,4,5],[0.02,0.03],[0.5,1.0,1.5],[40,55,100]):
        e,x,t=run_p3('fresh',trail=tr_,lo=lo,hi=hi,tol=tol,k=k,N=N); m=metrics(e,x,t,T0,T); rs.append(((lo,hi,tr_,tol,k,N),m))
    cg=np.array([m['cagr'] for _,m in rs]); cl=np.array([m['calmar'] for _,m in rs])
    print('%d neighbors: share cagr>0 %.2f; cagr median %.1f%% [min %.1f max %.1f]; calmar median %.2f; share calmar>=0.30 %.2f'%(len(rs),(cg>0).mean(),np.median(cg)*100,cg.min()*100,cg.max()*100,np.median(cl),(cl>=0.30).mean()))
    print('\n######## criterion 6: slippage / delay / risk tier on FRESH')
    for sl in (0.0,0.0005,0.001,0.002):
        e,x,t=run_p3('fresh',slip=sl); print(' slip %.2f%%/side'%(sl*100),R(metrics(e,x,t,T0,T)))
    e,x,t=run_p3('fresh',delay=1); print(' entry 1 day later',R(metrics(e,x,t,T0,T)))
    for rk in (0.01,0.02,0.03): e,x,t=run_p3('fresh',risk=rk); print(' risk %d%%'%(rk*100),R(metrics(e,x,t,T0,T)))
    print('\n######## criterion 7 (informational): random entries, same gate and exits, 200 runs, FRESH')
    cd=p3_cands('fresh'); uni=np.array(UNIV['fresh']); spyi=SI['SPY']
    Ok=(C>EMA200)&(SLOPE5>0)&np.isfinite(ATR)&np.isfinite(HH22)
    nsig={t:len(l) for t,l in cd.items()}; rng=np.random.default_rng(11); cgs=[];ars=[]
    for run in range(200):
        rc={}
        for t,n in nsig.items():
            el=[s for s in uni if Ok[s,t]]
            if not el: continue
            pk=rng.choice(el,size=min(n,len(el)),replace=False)
            rc[t]=[(float(rng.random()),int(s),float(L[s,t-0]-1.5*ATR[s,t]),'pb',0.0) for s in pk]
        e,x,t=sim(rc,trend_gate='spy200',trail_mult=4,risk=RISK); m=metrics(e,x,t,T0,T); cgs.append(m['cagr']); ars.append(m['avgR'])
    e1,x1,t1=run_p3('fresh'); mP=metrics(e1,x1,t1,T0,T)
    print('random: cagr mean %.1f%% [p5 %.1f p95 %.1f], avgR mean %.2f [p95 %.2f]; P-0003 cagr %.1f%% avgR %.2f; share random>=P-0003: cagr %.3f avgR %.3f'%(np.mean(cgs)*100,np.percentile(cgs,5)*100,np.percentile(cgs,95)*100,np.mean(ars),np.percentile(ars,95),mP['cagr']*100,mP['avgR'],(np.array(cgs)>=mP['cagr']).mean(),(np.array(ars)>=mP['avgR']).mean()))
