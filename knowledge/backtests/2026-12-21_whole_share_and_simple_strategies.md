# Whole-share mode and simple strategies vs the 5%-a-month goal (2016-12 to 2026-12)

Backtest results are NOT realized P&L. Nothing live changed. Scripts: `whole_share_test.py`, `simple_strategies_test.py`.

## Whole-share-only mode (so every position can have a resting stop order)
Watchlist names that fit under the 20% notional cap as a whole share (prices at the 2026-12-18 close):
| Account | Names that fit (of 27) |
|---|---|
| $102 | 0 (6 fit only if 100% of the account went into one share) |
| $250 | 3 (SCHD, SOXL, XLU) |
| $500 | 6 |
| $1,000 | 9 |
| $2,500 | 20 |
| $5,000 | 24 |
| $10,000 | 27 |
At about $102 whole-share-only mode cannot trade anything. The backtest of P-0003 at a $102 start showed 99 trades only because the data is split-adjusted, which makes past share prices look cheaper than they were, so ignore that row. From about $2,500 up, whole-share mode behaves like fractional (CAGR 8.5-11.4% vs 9.9-10.3%).

## Simple strategies against "at least +5% every month"
Long-only, cash, allowed instruments, 5 bp per unit traded, signals at the close, 119 full months.
| Strategy | CAGR | Max DD | Months >= +5% | Months > 0 | Worst month | Worst year |
|---|---|---|---|---|---|---|
| SPY buy and hold | 12.7% | -34% | 18% | 67% | -13% | -19% |
| QQQ buy and hold | 19.1% | -36% | 28% | 65% | -14% | -33% |
| QQQ when above 200EMA, else cash | 14.0% | -26% | 24% | 60% | -14% | -18% |
| TQQQ (3x) buy and hold | 35.4% | -82% | 51% | 61% | -38% | -79% |
| TQQQ when QQQ above 200EMA, else cash | 30.3% | -62% | 46% | 56% | -37% | -45% |
| UPRO (3x) buy and hold | 25.1% | -77% | 48% | 63% | -48% | -57% |
| UPRO when SPY above 200EMA, else cash | 18.5% | -59% | 41% | 58% | -24% | -54% |
| SOXL (3x) buy and hold | 28.3% | -91% | 50% | 56% | -57% | -86% |
| Best-3-month of TQQQ/UPRO/SOXL, monthly, SPY gate | 33.4% | -70% | 39% | 47% | -57% | -27% |
| Top-5 6-month momentum, 71 unselected stocks | 15.7-18.2% | -45% | 25-29% | 52-55% | -32% | -13% |
| Top-5 6-month momentum, 17 hindsight stocks | 26-30% | -31% | 32-35% | 58-61% | -16% | -22% |
| Current strategy (earlier tests) | 3-5% | -12 to -17% | not measured | | | |

## Findings
- No strategy tested made at least +5% in most months. The best hit rate was 51% (TQQQ buy and hold), at an -82% drawdown and a -79% year.
- +5% every month compounds to about +80% a year ($102 -> $183 after 1 year, about $590 after 3, about $1,900 after 5). The best long-run returns tested (30-35% a year) come only from 3x leveraged ETFs with drawdowns of 60-90%.
- 3x ETF results lean on one strong Nasdaq/semis bull market and on funds that survived to today.
