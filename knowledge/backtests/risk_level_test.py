import numpy as np,collections
from engine import *
from p3 import p3_cands, sub_idx
def mk_prog(uni):
    cd={}
    for kind,s in (('pb',sig_pullback()),('dc',sig_donchian()),('mr',sig_mr())):
        for t,l in build_cands([(kind,)+s],UNIV[uni]).items(): cd.setdefault(t,[]).extend(l)
    return cd
def ddx(eq):
    e=eq[T0:]; pk=np.maximum.accumulate(e); dd=e/pk-1; return dd.min(),(dd<-0.10).mean()
def worst_year(eq):
    w=(9,None)
    for y in sorted(set(d[:4] for d in DATES[T0:])):
        ii=[i for i in range(T0,T) if DATES[i][:4]==y]; a0=max(ii[0]-1,T0); r=eq[ii[-1]]/eq[a0]-1
        if w[1] is None or r<w[1]: w=(y,r)
    return w
CAPS={'caps fixed (20% notional, 5% heat, 2% sector)':dict(notional=0.20,heat=0.05,sector_risk=0.02),
      'caps scaled with risk':None}
def caps_scaled(r): return dict(notional=min(0.5,max(0.20,r*6)),heat=min(0.30,max(0.05,r*2.5)),sector_risk=min(0.15,max(0.02,r*1.0)))
def row(m,eq,tr):
    d,t10=ddx(eq); wy=worst_year(eq)
    R=[(x[5]-x[4])*x[6]/x[7] for x in tr if x[7]>0]; worstR=min(R) if R else 0
    return 'cagr %5.1f%% mdd %6.1f%% cal %4.2f expo %2.0f%% | >10%%dd %2.0f%% of days | worst yr %s %+.0f%% | worst trade %.1fR'%(m['cagr']*100,d*100,m['calmar'],m['expo']*100,t10*100,wy[0],wy[1]*100,worstR)
for uni,lab in (('nf','71 UNSELECTED symbols (NEW40 + FRESH31)'),):
    print('\n#####',lab)
    cdP=p3_cands(uni); cdG=mk_prog(uni)
    for sname,cd,kw in (('P-0003 (SPY>200EMA gate, 4x trail)',cdP,dict(trend_gate='spy200',trail_mult=4)),('current strategy (regime gate, MR, GLD)',cdG,dict(trend_gate='regime',mr_gate='range',trail_mult=3.0,mr_ts=7,gld=0.2))):
        print('\n ==',sname)
        for cname in CAPS:
            print('  --',cname)
            for r in (0.02,0.03,0.04,0.05,0.06,0.08,0.10):
                caps=CAPS[cname] or caps_scaled(r)
                eq,ex,tr=sim(cd,risk=r,max_pos=6,per_sector=2,**caps,**kw); m=metrics(eq,ex,tr,T0,T)
                print('   risk %2d%% '%(r*100)+row(m,eq,tr))
print('\n##### STOP QUALITY: how a stop is checked (P-0003, risk 5%, scaled caps, 71 symbols)')
cdP=p3_cands('nf'); r=0.05
for mode,lab in (('intraday','resting stop fills at the stop (or the open if it gaps through)'),('close','stop only checked at the close, exit next open (worst case for run-cadence checks)')):
    eq,ex,tr=sim(cdP,risk=r,trend_gate='spy200',trail_mult=4,stop_mode=mode,**caps_scaled(r)); m=metrics(eq,ex,tr,T0,T)
    stops=[(x[5]-x[4])*x[6]/x[7] for x in tr if x[7]>0 and x[5]<x[4]]
    print(' %-82s'%lab,row(m,eq,tr),'| avg losing trade %.2fR, p5 %.2fR'%(np.mean(stops),np.percentile(stops,5)))
print('\n##### Same, at 2% risk')
for mode in ('intraday','close'):
    eq,ex,tr=sim(cdP,risk=0.02,trend_gate='spy200',trail_mult=4,stop_mode=mode); m=metrics(eq,ex,tr,T0,T); print(' ',mode,row(m,eq,tr))
print('\n##### Initial stop distance in the P-0003 trades (stop % below entry), 71 symbols')
eq,ex,tr=sim(cdP,risk=0.02,trend_gate='spy200',trail_mult=4)
dist=[x[7]/(x[4]*x[6])*100 for x in tr if x[6]>0]
print(' median %.1f%%, p10 %.1f%%, p90 %.1f%%; share of trades capped by 20%% notional: n/a'%(np.median(dist),np.percentile(dist,10),np.percentile(dist,90)))
cap_hit=np.mean([x[4]*x[6]/100000>0.19 for x in tr]); print(' share of trades sized at the 20%% notional cap (>=19%% of ~$100k start equity): %.0f%%'%(cap_hit*100))
