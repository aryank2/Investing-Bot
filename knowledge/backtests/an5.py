import json,collections
from engine import *
ch=json.load(open('champion.json'))
sg=[];tg={};tm={};mrg='any';mrts=7
for kind,sp,uni,sm in ch['champion']:
    f={'pb':sig_pullback,'dc':sig_donchian,'mr':sig_mr}[kind]
    sg.append((kind,uni,f(**sp)))
    if kind in('pb','dc'): tg[kind]=sm['trend_gate'];tm[kind]=sm['trail_mult']
    else: mrg=sm['mr_gate'];mrts=sm['mr_ts']
cd={}
for kind,uni,s in sg:
    for t,l in build_cands([(kind,)+s],UNIV[uni]).items(): cd.setdefault(t,[]).extend(l)
eq,ex,tr=sim(cd,trend_gate=tg,trail_mult=tm,mr_gate=mrg,mr_ts=mrts,gld=ch['gld'],risk=0.01)
print('trades by kind',collections.Counter(x[0] for x in tr))
for y in sorted(set(d[:4] for d in DATES[T0:])):
    idx=[i for i,d in enumerate(DATES) if d[:4]==y and i>=T0]; a0=max(idx[0]-1,T0); b=idx[-1]
    print(y,'champion %6.1f%%  SPY %6.1f%%  QQQ %6.1f%%'%((eq[b]/eq[a0]-1)*100,(C[SI['SPY'],b]/C[SI['SPY'],a0]-1)*100,(C[SI['QQQ'],b]/C[SI['QQQ'],a0]-1)*100))
# Dec 2026 behaviour
i=DATES.index('2026-12-18'); j=DATES.index('2026-12-01'); print('Dec 1-18 2026 champion %.1f%% SPY %.1f%%'%((eq[i]/eq[j-1]-1)*100,(C[SI['SPY'],i]/C[SI['SPY'],j-1]-1)*100))
print('open pos at end:',[ (SYMS[x[1]],x[0],DATES[x[2]]) for x in tr if x[3]==T-1][:10])
