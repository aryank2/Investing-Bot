import itertools, json, sys, time
from multiprocessing import Pool
from engine import *

BANDS=[(35,55),(30,60),(40,50),(25,65)]
def run_one(task):
    kind, sp, unis, sims = task
    if kind=='pb': sg=sig_pullback(**sp)
    elif kind=='dc': sg=sig_donchian(**sp)
    else: sg=sig_mr(**sp)
    out=[]
    for uni in unis:
        cd=build_cands([(kind,)+sg],UNIV[uni])
        for sm in sims:
            eq,ex,tr=sim(cd,**sm)
            out.append(dict(kind=kind,sp=sp,uni=uni,sm=sm,
                full=metrics(eq,ex,tr,T0,T),train=metrics(eq,ex,tr,T0,TRAIN_END),test=metrics(eq,ex,tr,TRAIN_END,T)))
    return out

def tasks():
    unis=['stocks','etf','all','all_nolev']
    ts=[]
    for tol,(lo,hi),k,sw,conf,rs in itertools.product([0.01,0.02,0.03],BANDS,[0.5,1,1.5,2],[5,10,20],['macd_or_roc','none'],[True,False]):
        sims=[dict(trend_gate=g,trail_mult=tm) for g in ['regime','spy200','none'] for tm in [2,3,4]]
        ts.append(('pb',dict(tol=tol,lo=lo,hi=hi,k=k,sw=sw,conf=conf,rs_filter=rs),unis,sims))
    for N,vm,k,rs in itertools.product([20,40,55,100],[1.0,1.5,2.0],[0.5,1,1.5],[True,False]):
        sims=[dict(trend_gate=g,trail_mult=tm) for g in ['regime','spy200','none'] for tm in [2,3,4]]
        ts.append(('dc',dict(N=N,vm=vm,k=k,rs_filter=rs),unis,sims))
    for z,r,k in itertools.product([1.5,2.0,2.5],[5,10,15],[1,2,3]):
        sims=[dict(mr_gate=g,mr_ts=ts_) for g in ['range','nobear','any'] for ts_ in [5,7,10]]
        ts.append(('mr',dict(z=z,r=r,k=k),unis,sims))
    return ts

if __name__=='__main__':
    t=time.time(); ts=tasks(); print(len(ts),'signal sets',flush=True)
    res=[]
    with Pool(4) as p:
        for i,o in enumerate(p.imap_unordered(run_one,ts,chunksize=4)):
            res.extend(o)
            if i%200==0: print(i,len(res),round(time.time()-t),flush=True)
    json.dump(res,open('grid_results.json','w'),default=float)
    print('done',len(res),round(time.time()-t))
