# Walk-forward search for the best strategy + risk management (2006-06 to 2026-12)

Backtest results are NOT realized P&L. Nothing live changed. Scripts: `lg.py`, `wf_grid.py`, `wf_an.py`, `wf_final.py`.

## Method
- Data: Robinhood daily bars for SPY, QQQ, GLD, UPRO, TQQQ (about 20 years, includes 2008). Before the 3x funds existed (UPRO before 2009-06, TQQQ before 2010-02) their returns were built as 3x the daily return of SPY/QQQ with no extra cost; against the real funds over their first 3 years this under-states real results slightly (167% vs 180%), so it is mildly conservative. Trading starts 2008-05 after a 250-day warm-up. SPY/QQQ are price-only (no dividends, about -1.5%/yr vs total return); the 3x funds include theirs.
- 9,216 strategy variants: asset (SPY, QQQ, UPRO, TQQQ) x trend signal (SPY or QQQ above SMA 100/150/200/250, 0-2% band) x exposure cap (33-100%) x volatility target x trailing stop (3/5/8 ATR) x GLD when out. Signals at the close, costs 5-10 bp per unit traded.
- Honest selection test: expanding-window walk-forward. For each year 2011-2026, choose parameters using only earlier data under a drawdown budget (20/30/40/50%), then trade that year. The chained out-of-sample result is what a person following this procedure would have got.

## Out-of-sample walk-forward (2011-2026)
| Procedure | CAGR | Max DD | Months >= +5% | Worst year |
|---|---|---|---|---|
| DD budget 20%, top-20 ensemble | 9.8% | -23% | 19% | -21% |
| DD budget 30%, top-20 ensemble | 14.0% | -32% | 29% | -29% |
| DD budget 40%, top-20 ensemble | 16.4% | -46% | 32% | -44% |
| DD budget 50%, top-20 ensemble | 19.9% | -60% | 36% | -55% |
| DD budget 30%, single best each year | 11.5% | -54% | 26% | -50% |
| Buy and hold SPY | 11.6% | -34% | 14% | -19% |
| Buy and hold QQQ | 17.2% | -36% | 22% | -33% |
| Buy and hold TQQQ | 36.4% | -82% | 49% | -79% |
| QQQ above 200SMA, hold QQQ | 12.0% | -22% | 19% | -18% |
| TQQQ when QQQ above 200SMA, 100% | 27.9% | -55% | 43% | -45% |
| TQQQ when QQQ above 200SMA, 50% | 16.3% | -31% | 30% | -25% |

- Picking the single best variant each year overshot its drawdown budget (30% budget gave -54%). Averaging the top 20 stayed closer (-32%).
- No walk-forward procedure beat simply holding QQQ on return; none delivered +5% in most months (best 39%, at -65% drawdown).

## The most stable candidate (full 2008-2026, fixed rule, no fitting beyond the choice of 200 days)
TQQQ held when QQQ closes above its 200-day average, otherwise cash, at 50% of the account: 15.4% CAGR, -31.4% max drawdown, 52 entries in 18.5 years; positive in every sub-period (2008-12 +3.0%, 2013-17 +22.5%, 2018-22 +15.4%, 2023-26 +21.3%).
- Plateau: SMA 100-250 days and exposure 33-100% all work smoothly (50% exposure: 11.6-16.9% CAGR, -22% to -39% DD). It is not a knife-edge setting.
- Signal on SPY instead of QQQ: 14.6% / -37.3%. Band 0-1%: same; 2%: worse.
- Trailing stops hurt: 3 ATR 2.2%, 5 ATR 5.4%, 8 ATR 11.5% vs 15.4% with none. The trend exit is the protection.
- Volatility target at 100% exposure: 25% target 17.1% / -34.5%; 15% target 11.0% / -22.9%.
- GLD when out of the market: no gain (15.3% / -36.7%).
- Costs: +0.3% extra slippage per side takes it to 13.0%.
- It does NOT avoid crashes: 2018 Q4 -20.6% (QQQ -19.2%), COVID -30.4% (QQQ -27.3%), 2022 -25.4% (QQQ -32.4%). In 2008 it stayed out and lost about 0% (QQQ -43%), but that period uses constructed 3x returns.
- Average month +1.3% to +1.5% and about 30% of months at +5% or more. The +5%-every-month goal is not reached by anything tested.

## Confidence
Not 100%. There are only a handful of independent bear markets (2008, 2011, 2015-16, 2018, 2020, 2022); the 3x history before 2010 is constructed; the choice of this family (trend filter on a Nasdaq 3x fund) benefits from knowing Nasdaq did well; SPY/QQQ lack dividends; execution is assumed at the close. Moderate confidence that the 200-day trend rule lowers drawdown relative to buy-and-hold; low confidence that it beats buy-and-hold on return.
