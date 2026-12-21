import json, collections, numpy as np
R=json.load(open('grid_results.json'))
print(len(R))
def key(r): return json.dumps([r['kind'],r['sp'],r['uni'],r['sm']],sort_keys=True)
for kind in ('pb','dc','mr'):
    rs=[r for r in R if r['kind']==kind and r['full'] and r['train'] and r['test']]
    print('\n==',kind,len(rs))
    for nm,f in (('cagr',lambda r:r['full']['cagr']),('calmar',lambda r:r['full']['calmar'])):
        v=np.array([f(r) for r in rs]); print(nm,'full: median %.3f p10 %.3f p90 %.3f max %.3f; share>0 %.2f'%(np.median(v),np.percentile(v,10),np.percentile(v,90),v.max(),(v>0).mean()))
    tr=np.array([r['train']['calmar'] for r in rs]); te=np.array([r['test']['calmar'] for r in rs])
    print('corr train-calmar vs test-calmar: %.2f'%np.corrcoef(tr,te)[0,1])
    ok=[r for r in rs if r['train']['n']>=30]
    top=sorted(ok,key=lambda r:-r['train']['calmar'])[:10]
    print('top10 by TRAIN calmar -> test:')
    for r in top: print(' ',r['sp'],r['uni'],r['sm'],'| train cagr %.1f%% dd %.1f%% n%d calmar %.2f | test cagr %.1f%% dd %.1f%% n%d calmar %.2f'%(r['train']['cagr']*100,r['train']['mdd']*100,r['train']['n'],r['train']['calmar'],r['test']['cagr']*100,r['test']['mdd']*100,r['test']['n'],r['test']['calmar']))
    print('top10 train mean test calmar %.2f vs all-variant mean test calmar %.2f'%(np.mean([r['test']['calmar'] for r in top]),te.mean()))
