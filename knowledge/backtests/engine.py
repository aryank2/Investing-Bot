"""Backtest engine for the RH Bot strategies (daily bars, long-only, cash account).
Signals on close of day t -> entry at open of t+1. Stops intraday (gap-aware). Costs: slippage per side.
Prices are split-adjusted, NOT dividend-adjusted; cash earns 0. Watchlist is today's (survivorship bias).
"""
import json, math
import numpy as np

D = json.load(open('data.json'))
import os
if os.path.exists('data2.json'): D.update(json.load(open('data2.json')))
_d3='data3.json'
if os.path.exists(_d3):
    _x=json.load(open(_d3)); _x.pop('LIN',None); D.update(_x)
DATES = [b[0] for b in D['SPY']]
T = len(DATES)
SYMS = [s for s in D if s not in ('BIL',)]
SI = {s: i for i, s in enumerate(SYMS)}
S = len(SYMS)
def arr(k): return np.array([[b[k] for b in D[s]] for s in SYMS], dtype=float)
O, H, L, C, V = arr(1), arr(2), arr(3), arr(4), arr(5)
T0 = next(i for i, d in enumerate(DATES) if d >= '2016-12-01')
TRAIN_END = next(i for i, d in enumerate(DATES) if d >= '2023-01-01')  # test starts here

STOCKS = ['AAPL','MSFT','NVDA','GOOGL','AMZN','META','AVGO','LLY','UNH','JPM','V','COST','TSM','ASML','NOW','CRM','AMD']
ETFS = ['SPY','QQQ','SCHD','SMH','SOXL','TQQQ','UPRO']
LEV = {'SOXL','TQQQ','UPRO'}
SECTOR = {}
for s in ['AAPL','MSFT','NVDA','GOOGL','AMZN','META','AVGO','TSM','ASML','NOW','CRM','AMD','QQQ','SMH','SOXL','TQQQ']: SECTOR[s]='tech'
for s in ['LLY','UNH']: SECTOR[s]='health'
for s in ['JPM','V']: SECTOR[s]='fin'
SECTOR['COST']='staples'; SECTOR['XLP']='staples'; SECTOR['XLU']='util'
for s in ['SPY','SCHD','UPRO']: SECTOR[s]='broad'
SECTOR['GLD']='gold'
NEW = ['INTC','IBM','GE','XOM','CVX','PFE','KO','PEP','WMT','DIS','BA','CSCO','VZ','T','MRK','JNJ','PG','HD','MCD','NKE','CVS','WFC','BAC','C','ORCL','QCOM','TXN','ADBE','NFLX','PYPL','AMGN','GILD','MMM','CAT','HON','LMT','UPS','SBUX','F','GM']
for _s in ['INTC','CSCO','ORCL','QCOM','TXN','ADBE','IBM']: SECTOR[_s]='tech'
for _s in ['NFLX','DIS','T','VZ']: SECTOR[_s]='comm'
for _s in ['PFE','MRK','JNJ','AMGN','GILD','CVS']: SECTOR[_s]='health'
for _s in ['XOM','CVX']: SECTOR[_s]='energy'
for _s in ['KO','PEP','WMT','PG']: SECTOR[_s]='staples'
for _s in ['WFC','BAC','C','PYPL']: SECTOR[_s]='fin'
for _s in ['GE','BA','MMM','CAT','HON','LMT','UPS']: SECTOR[_s]='industrial'
for _s in ['HD','MCD','NKE','SBUX','F','GM']: SECTOR[_s]='discretionary'
FRESH = ['ABBV','ABT','TMO','DHR','NEE','UNP','LOW','TGT','MDLZ','MO','PM','CL','SO','DUK','AXP','GS','MS','BLK','SCHW','BKNG','ISRG','INTU','AMAT','MU','LRCX','KLAC','ADI','TJX','SYK','ZTS','REGN']
for _s in ['ABBV','ABT','TMO','DHR','ZTS','SYK','REGN','ISRG']: SECTOR[_s]='health'
for _s in ['NEE','SO','DUK']: SECTOR[_s]='util'
SECTOR['UNP']='industrial'
for _s in ['LOW','TGT','TJX','BKNG']: SECTOR[_s]='discretionary'
for _s in ['MDLZ','MO','PM','CL']: SECTOR[_s]='staples'
for _s in ['AXP','GS','MS','BLK','SCHW']: SECTOR[_s]='fin'
for _s in ['INTU','AMAT','MU','LRCX','KLAC','ADI']: SECTOR[_s]='tech'
UNIV = {
    'stocks': [SI[s] for s in STOCKS],
    'etf': [SI[s] for s in ETFS],
    'all': [SI[s] for s in STOCKS + ETFS],
    'fresh': [SI[s] for s in FRESH if s in SI],
    'all88': [SI[s] for s in STOCKS + NEW + FRESH if s in SI],
    'nf': [SI[s] for s in NEW + FRESH if s in SI],
    'new': [SI[s] for s in NEW if s in SI],
    'old_new': [SI[s] for s in STOCKS + NEW if s in SI],
    'all_nolev': [SI[s] for s in STOCKS + ETFS if s not in LEV],
}

def ema(x, span):
    a = 2/(span+1); o = np.empty_like(x); o[:, 0] = x[:, 0]
    for i in range(1, x.shape[1]): o[:, i] = a*x[:, i] + (1-a)*o[:, i-1]
    return o
def wilder(x, p):  # x [S,T]; seeded by SMA of first p valid
    o = np.full_like(x, np.nan); o[:, p-1] = x[:, :p].mean(axis=1)
    for i in range(p, x.shape[1]): o[:, i] = (o[:, i-1]*(p-1) + x[:, i])/p
    return o
def rolling_mean(x, n):
    c = np.cumsum(np.insert(x, 0, 0, axis=1), axis=1); o = np.full_like(x, np.nan)
    o[:, n-1:] = (c[:, n:] - c[:, :-n])/n; return o
def rolling_std(x, n):
    m = rolling_mean(x, n); m2 = rolling_mean(x*x, n); return np.sqrt(np.maximum(m2 - m*m, 0))
def rolling_max(x, n):
    o = np.full_like(x, np.nan)
    for i in range(n-1, x.shape[1]): o[:, i] = x[:, i-n+1:i+1].max(axis=1)
    return o
def rolling_min(x, n):
    o = np.full_like(x, np.nan)
    for i in range(n-1, x.shape[1]): o[:, i] = x[:, i-n+1:i+1].min(axis=1)
    return o
def shift(x, k):
    o = np.full_like(x, np.nan); o[:, k:] = x[:, :-k]; return o

prevC = shift(C, 1)
TR = np.maximum(H-L, np.maximum(np.abs(H-prevC), np.abs(L-prevC))); TR[:, 0] = (H-L)[:, 0]
ATR = wilder(TR, 14)
EMA20, EMA50, EMA200 = ema(C, 20), ema(C, 50), ema(C, 200)
dlt = C - prevC; dlt[:, 0] = 0
def rsi(p):
    g = wilder(np.maximum(dlt, 0), p); l = wilder(np.maximum(-dlt, 0), p)
    return np.where(l == 0, 100.0, 100 - 100/(1 + g/np.where(l == 0, 1, l)))
RSI14, RSI2 = rsi(14), rsi(2)
SMA20 = rolling_mean(C, 20); STD20 = rolling_std(C, 20)
Z = (C - SMA20)/np.where(STD20 == 0, np.nan, STD20)
MACD = ema(C, 12) - ema(C, 26)
ROC63 = C/shift(C, 63) - 1
RS = ROC63 - ROC63[SI['SPY']][None, :]
VAVG = rolling_mean(V, 20)
SLOPE5 = EMA200 - shift(EMA200, 5)
LOW_MIN = {n: rolling_min(L, n) for n in (5, 10, 20)}
HH_PRIOR = {n: shift(rolling_max(H, n), 1) for n in (20, 40, 55, 100)}
HH22 = rolling_max(H, 22)

# ---- SPY regime ----
def spy_regime():
    i = SI['SPY']; c, h, l = C[i], H[i], L[i]; n = len(c)
    tr = TR[i]
    up = np.zeros(n); dn = np.zeros(n); up[1:] = h[1:]-h[:-1]; dn[1:] = l[:-1]-l[1:]
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    def w(x):
        o = np.full(n, np.nan); o[14] = x[1:15].mean()
        for k in range(15, n): o[k] = (o[k-1]*13 + x[k])/14
        return o
    atr = w(tr); sp = w(pdm); sm = w(mdm)
    pdi = 100*sp/atr; mdi = 100*sm/atr; dx = 100*np.abs(pdi-mdi)/(pdi+mdi)
    adx = np.full(n, np.nan); s0 = 27
    adx[s0] = np.nanmean(dx[14:s0+1])
    for k in range(s0+1, n): adx[k] = (adx[k-1]*13 + dx[k])/14
    atrp = atr/c*100
    pct = np.full(n, np.nan)
    for k in range(252, n):
        w_ = atrp[k-251:k+1]; pct[k] = (w_ < atrp[k]).mean()*100
    e20, e50, e200 = EMA20[i], EMA50[i], EMA200[i]; sl = SLOPE5[i]
    aligned = (e20 > e50) & (e50 > e200)
    reg = np.full(n, 5, dtype=int)  # 5 flat
    flat = np.abs(sl)/e200 < 0.002
    reg = np.where((adx < 20) & flat, 4, reg)
    reg = np.where((adx >= 20) & (adx <= 25) & aligned, 3, reg)
    reg = np.where((adx > 25) & aligned & (sl > 0), 2, reg)
    reg = np.where((pct > 85) & ~(adx > 25), 1, reg)
    reg = np.where((c < e200) & (sl < 0), 0, reg)
    reg = np.where(np.isnan(adx) | np.isnan(pct) | np.isnan(sl), 5, reg)
    return reg, adx
REG, ADX = spy_regime()
REGN = {0: 'BEAR', 1: 'VOLATILE', 2: 'STRONG', 3: 'WEAK', 4: 'RANGE', 5: 'FLAT'}
GLD = SI['GLD']

# ---- signals ----
def trend_ok(rs_filter=True, aligned=True):
    ok = (C > EMA200) & (SLOPE5 > 0)
    if aligned: ok &= (EMA20 > EMA50) & (EMA50 > EMA200)
    if rs_filter: ok &= (RS > 0)
    return ok

def sig_pullback(tol=0.02, lo=35, hi=55, k=1.0, sw=10, conf='macd_or_roc', rs_filter=True, aligned=True):
    ok = trend_ok(rs_filter, aligned) & (C <= EMA20*(1+tol)) & (C > prevC) & (RSI14 >= lo) & (RSI14 <= hi)
    if conf == 'macd_or_roc': ok &= (MACD > 0) | (ROC63 > 0)
    stop = LOW_MIN[sw] - k*ATR
    return ok, stop, RS, None

def sig_donchian(N=55, vm=1.5, k=1.0, rs_filter=True, aligned=True):
    ok = trend_ok(rs_filter, aligned) & (C > HH_PRIOR[N]) & (V >= vm*VAVG)
    stop = HH_PRIOR[N] - k*ATR
    return ok, stop, RS, None

def sig_mr(z=2.0, r=10, k=2.0):
    ok = (C > EMA200) & (SLOPE5 >= 0) & (Z <= -z) & (RSI2 < r)
    stop = L - k*ATR
    return ok, stop, -Z, SMA20

def build_cands(sigs, universe):
    """sigs: list of (kind, ok, stop, rank, target). -> cands[t] list of (rank, s, stop, kind, target)"""
    cands = {}
    umask = np.zeros(S, bool); umask[universe] = True
    for kind, ok, stop, rank, target in sigs:
        ok = ok & umask[:, None] & np.isfinite(stop) & np.isfinite(rank)
        ok[:, :T0-1] = False
        ss, tt = np.nonzero(ok)
        for s, t in zip(ss, tt):
            cands.setdefault(int(t), []).append((float(rank[s, t]), int(s), float(stop[s, t]), kind, float(target[s, t]) if target is not None else 0.0))
    return cands

# ---- simulator ----
def sim(cands, risk=0.01, trend_gate='regime', mr_gate='range', trail_mult=3.0, be=True, bear_exit=True,
        mr_ts=7, gld=0.0, stop_mode='intraday', whole=False, slip=0.0005, max_pos=6, per_sector=2, heat=0.05, sector_risk=0.02, notional=0.20,
        start=None, equity0=100000.0):
    start = T0 if start is None else start
    cash = equity0; pos = []  # dict
    eq = np.full(T, np.nan); expo = np.full(T, np.nan); trades = []
    pend_exit = set(); pend_entry = []
    for t in range(start, T):
        # 1. pending exits at open
        if pend_exit:
            keep = []
            for p in pos:
                if id(p) in pend_exit:
                    px = O[p['s'], t]*(1-slip); cash += p['sh']*px
                    trades.append((p['kind'], p['s'], p['t_in'], t, p['entry'], px, p['sh'], p['r0']));
                else: keep.append(p)
            pos = keep; pend_exit = set()
        # equity at open (for sizing) ~ cash + positions at open
        eq_open = cash + sum(p['sh']*O[p['s'], t] for p in pos)
        # 2. pending entries at open
        if pend_entry:
            ordered = sorted(pend_entry, key=lambda x: -x[0])
            for rank, s, stop, kind, target, half in ordered:
                if len(pos) >= max_pos: break
                if any(p['s'] == s for p in pos): continue
                sec = SECTOR.get(SYMS[s], s)
                if sum(1 for p in pos if SECTOR.get(SYMS[p['s']], p['s']) == sec) >= per_sector: continue
                entry = O[s, t]*(1+slip)
                if not (stop < entry): continue
                rps = entry - stop
                rd = eq_open*risk*(0.5 if half else 1.0)
                sh = rd/rps
                sh = min(sh, notional*eq_open/entry, cash/entry)
                if whole: sh = float(math.floor(sh))
                if sh <= 0: continue
                new_risk = sh*rps
                cur_risk = sum(max(0.0, p['sh']*(O[p['s'], t] - p['stop'])) for p in pos)
                if cur_risk + new_risk > heat*eq_open: continue
                sec_risk = sum(max(0.0, p['sh']*(O[p['s'], t] - p['stop'])) for p in pos if SECTOR.get(SYMS[p['s']], p['s']) == sec)
                if sec_risk + new_risk > sector_risk*eq_open: continue
                cash -= sh*entry
                pos.append(dict(s=s, kind=kind, sh=sh, entry=entry, stop=stop, r0=new_risk, t_in=t, target=target, hi=entry))
            pend_entry = []
        # 3. intraday stops / targets
        keep = []
        for p in pos:
            s = p['s']
            if stop_mode == 'intraday' and L[s, t] <= p['stop']:
                px = min(O[s, t], p['stop'])*(1-slip); cash += p['sh']*px
                trades.append((p['kind'], s, p['t_in'], t, p['entry'], px, p['sh'], p['r0'])); continue
            if p['kind'] == 'mr' and p['t_in'] < t and H[s, t] >= p['target']:
                px = max(O[s, t], p['target'])*(1-slip); cash += p['sh']*px
                trades.append((p['kind'], s, p['t_in'], t, p['entry'], px, p['sh'], p['r0'])); continue
            keep.append(p)
        pos = keep
        # overlay GLD in BEAR (decided at prior close)
        if gld > 0 and t > start and REG[t-1] == 0:
            pe = cash + sum(p['sh']*C[p['s'], t-1] for p in pos)
            cash += gld*pe*(C[GLD, t]/C[GLD, t-1] - 1)
        # 4. close: update trailing, decide exits
        for p in pos:
            s = p['s']
            if stop_mode == 'close' and C[s, t] <= p['stop']: pend_exit.add(id(p)); continue
            if p['kind'] in ('pb', 'dc'):
                tm = trail_mult[p['kind']] if isinstance(trail_mult, dict) else trail_mult
                ch = HH22[s, t] - tm*ATR[s, t]
                if ch > p['stop']: p['stop'] = ch
                if be and C[s, t] >= p['entry'] + (p['entry'] - (p['entry'] - p['r0']/p['sh'])) and p['stop'] < p['entry']:
                    p['stop'] = p['entry']
                if bear_exit and REG[t] == 0 and p['t_in'] < t: pend_exit.add(id(p))
            else:
                if t - p['t_in'] >= mr_ts: pend_exit.add(id(p))
        eq[t] = cash + sum(p['sh']*C[p['s'], t] for p in pos)
        expo[t] = (sum(p['sh']*C[p['s'], t] for p in pos)/eq[t]) if pos else 0.0
        # 5. new entries for t+1
        if t + 1 < T and t in cands:
            rg = REG[t]
            for rank, s, stop, kind, target in cands[t]:
                if kind in ('pb', 'dc'):
                    tg = trend_gate[kind] if isinstance(trend_gate, dict) else trend_gate
                    if tg == 'regime':
                        if rg not in (2, 3): continue
                        half = rg == 3
                    elif tg == 'spy200':
                        if not (C[SI['SPY'], t] > EMA200[SI['SPY'], t]): continue
                        half = False
                    else: half = False
                else:
                    if mr_gate == 'range' and rg != 4: continue
                    if mr_gate == 'nobear' and rg == 0: continue
                    half = False
                pend_entry.append((rank, s, stop, kind, target, half))
    # close out open positions at last close for stats
    for p in pos:
        trades.append((p['kind'], p['s'], p['t_in'], T-1, p['entry'], C[p['s'], T-1], p['sh'], p['r0']))
    return eq, expo, trades

def metrics(eq, expo, trades, a, b):
    e = eq[a:b]; e = e[~np.isnan(e)]
    if len(e) < 30: return None
    ret = e[-1]/e[0] - 1; yrs = len(e)/252
    cagr = (e[-1]/e[0])**(1/yrs) - 1 if e[-1] > 0 else -1
    dd = (e/np.maximum.accumulate(e) - 1).min()
    r = np.diff(e)/e[:-1]; sh = r.mean()/r.std()*math.sqrt(252) if r.std() > 0 else 0
    tr = [x for x in trades if a <= x[3] < b]
    pnl = [(x[5]-x[4])*x[6] for x in tr]; R = [p/x[7] for p, x in zip(pnl, tr) if x[7] > 0]
    wins = [p for p in pnl if p > 0]; loss = [p for p in pnl if p <= 0]
    pf = (sum(wins)/-sum(loss)) if loss and sum(loss) < 0 else float('inf') if wins else 0
    return dict(ret=ret, cagr=cagr, mdd=dd, sharpe=sh, calmar=(cagr/-dd if dd < 0 else 0), n=len(tr),
                win=(len(wins)/len(tr) if tr else 0), avgR=(float(np.mean(R)) if R else 0), pf=pf,
                expo=float(np.nanmean(expo[a:b])))

def bh(sym, a, b):
    i = SI[sym]; e = C[i, a:b]; yrs = len(e)/252
    return dict(ret=e[-1]/e[0]-1, cagr=(e[-1]/e[0])**(1/yrs)-1, mdd=(e/np.maximum.accumulate(e)-1).min())
