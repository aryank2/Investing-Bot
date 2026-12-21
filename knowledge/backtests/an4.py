import json,itertools,collections,numpy as np
from engine import *
R=json.load(open('grid_results.json'))
def line(nm,eq,ex,tr):
    out={}
    for w,(a,b) in (('FULL',(T0,T)),('TRAIN',(T0,TRAIN_END)),('TEST',(TRAIN_END,T))):
        m=metrics(eq,ex,tr,a,b); out[w]=m
    s=lambda m:'cagr %5.1f%% mdd %6.1f%% sh %4.2f cal %4.2f n%4d avgR %5.2f pf %4.2f'%(m['cagr']*100,m['mdd']*100,m['sharpe'],m['calmar'],m['n'],m['avgR'],m['pf'])
    print(f'{nm:34s} FULL {s(out["FULL"])}\n{"":34s} TRAIN {s(out["TRAIN"])}\n{"":34s} TEST  {s(out["TEST"])}')
    return out
def gen(r):
    k=r['kind']; sp=r['sp']
    if k=='pb': return sig_pullback(**sp)
    if k=='dc': return sig_donchian(**sp)
    return sig_mr(**sp)
def top_train(kind,n=5):
    rs=[r for r in R if r['kind']==kind and r['train'] and r['test'] and r['train']['n']>=30]
    rs.sort(key=lambda r:-r['train']['calmar']); out=[];seen=set()
    for r in rs:
        key=(json.dumps(r['sp'],sort_keys=True),r['uni'])
        if key in seen: continue
        seen.add(key); out.append(r)
        if len(out)==n:break
    return out
tops={k:top_train(k) for k in ('pb','dc','mr')}
# combos: universe must be shared -> use each variant's own universe by building cands per variant (union)
def build_combo(vs):
    cd={}
    for r in vs:
        c=build_cands([(r['kind'],)+gen(r)],UNIV[r['uni']])
        for t,l in c.items(): cd.setdefault(t,[]).extend(l)
    return cd
def simvs(vs,**kw):
    tg={};tm={};mrg='any';mrts=7
    for r in vs:
        if r['kind'] in('pb','dc'): tg[r['kind']]=r['sm']['trend_gate']; tm[r['kind']]=r['sm']['trail_mult']
        else: mrg=r['sm']['mr_gate']; mrts=r['sm']['mr_ts']
    tg.setdefault('pb','regime');tg.setdefault('dc','regime');tm.setdefault('pb',3);tm.setdefault('dc',3)
    return sim(build_combo(vs),trend_gate=tg,trail_mult=tm,mr_gate=mrg,mr_ts=mrts,**kw)
res=[]
for pb,dc,mr in itertools.product(tops['pb'],tops['dc'],tops['mr']):
    for gl in (0.0,0.2):
        eq,ex,tr=simvs([pb,dc,mr],gld=gl)
        mt=metrics(eq,ex,tr,T0,TRAIN_END);mf=metrics(eq,ex,tr,T0,T);ms=metrics(eq,ex,tr,TRAIN_END,T)
        res.append(((pb['sp'],pb['uni'],pb['sm']),(dc['sp'],dc['uni'],dc['sm']),(mr['sp'],mr['uni'],mr['sm']),gl,mt,mf,ms))
res.sort(key=lambda x:-x[4]['calmar'])
print('combined 3-module combos tested:',len(res))
print('TOP 5 by TRAIN calmar -> test')
for x in res[:5]: print(' pb',x[0],'\n dc',x[1],'\n mr',x[2],'gld',x[3],'\n   train cagr %.1f%% dd %.1f%% cal %.2f | test cagr %.1f%% dd %.1f%% cal %.2f | full cagr %.1f%% dd %.1f%%'%(x[4]['cagr']*100,x[4]['mdd']*100,x[4]['calmar'],x[6]['cagr']*100,x[6]['mdd']*100,x[6]['calmar'],x[5]['cagr']*100,x[5]['mdd']*100))
te=np.array([x[6]['calmar'] for x in res]); print('mean test calmar of all combos %.2f; top5-train mean %.2f; share test calmar>SPY BH test (0.94): %.2f'%(te.mean(),np.mean([x[6]['calmar'] for x in res[:5]]),(te>0.94).mean()))
best=res[0]
print('\n== Train-selected champion, detail (risk 1% / 2% / 3%) ==')
vs=[next(r for r in tops['pb'] if (r['sp'],r['uni'],r['sm'])==best[0]),next(r for r in tops['dc'] if (r['sp'],r['uni'],r['sm'])==best[1]),next(r for r in tops['mr'] if (r['sp'],r['uni'],r['sm'])==best[2])]
for rk in (0.01,0.02,0.03):
    eq,ex,tr=simvs(vs,gld=best[3],risk=rk); line(f'champion risk {rk*100:.0f}%',eq,ex,tr)
json.dump(dict(champion=[[v['kind'],v['sp'],v['uni'],v['sm']] for v in vs],gld=best[3]),open('champion.json','w'),default=float)
# max-profit (full-period CAGR) grid winners, flagged in-sample
print('\n== Highest FULL-period CAGR variants per module (in-sample, overfit-prone) ==')
for k in ('pb','dc','mr'):
    rs=sorted([r for r in R if r['kind']==k and r['full']],key=lambda r:-r['full']['cagr'])[:3]
    for r in rs: print(k,r['sp'],r['uni'],r['sm'],'full cagr %.1f%% mdd %.1f%% cal %.2f n%d | test cagr %.1f%%'%(r['full']['cagr']*100,r['full']['mdd']*100,r['full']['calmar'],r['full']['n'],r['test']['cagr']*100))
