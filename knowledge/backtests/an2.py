import json, collections, numpy as np
R=json.load(open('grid_results.json'))
def marg(kind, getter, label):
    rs=[r for r in R if r['kind']==kind and r['full'] and r['train'] and r['test']]
    g=collections.defaultdict(list)
    for r in rs: g[getter(r)].append(r)
    print(f'-- {kind} by {label}  (mean calmar full/train/test | mean cagr full | mean mdd full | mean trades)')
    for k,v in sorted(g.items(),key=lambda x:str(x[0])):
        m=lambda f:np.mean([f(r) for r in v])
        print('  %-14s calmar %.2f/%.2f/%.2f | cagr %.1f%% | mdd %.1f%% | n %.0f'%(k,m(lambda r:r['full']['calmar']),m(lambda r:r['train']['calmar']),m(lambda r:r['test']['calmar']),m(lambda r:r['full']['cagr'])*100,m(lambda r:r['full']['mdd'])*100,m(lambda r:r['full']['n'])))
for kind in ('pb','dc'):
    marg(kind,lambda r:r['sm']['trend_gate'],'trend_gate'); marg(kind,lambda r:r['sm']['trail_mult'],'trail_mult'); marg(kind,lambda r:r['uni'],'universe'); marg(kind,lambda r:r['sp']['rs_filter'],'rs_filter'); marg(kind,lambda r:r['sp']['k'],'stop k')
marg('pb',lambda r:(r['sp']['lo'],r['sp']['hi']),'rsi band'); marg('pb',lambda r:r['sp']['tol'],'tol'); marg('pb',lambda r:r['sp']['sw'],'swing n'); marg('pb',lambda r:r['sp']['conf'],'confirm')
marg('dc',lambda r:r['sp']['N'],'N'); marg('dc',lambda r:r['sp']['vm'],'vol mult')
marg('mr',lambda r:r['sm']['mr_gate'],'gate'); marg('mr',lambda r:r['uni'],'universe'); marg('mr',lambda r:r['sp']['z'],'z'); marg('mr',lambda r:r['sp']['r'],'rsi2'); marg('mr',lambda r:r['sp']['k'],'stop k'); marg('mr',lambda r:r['sm']['mr_ts'],'time stop')
