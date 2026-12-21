# Higher-exposure test of the trend strategies (2016-12 to 2026-12)

Backtest results are NOT realized P&L. Nothing here changes a live rule. Same method, costs and caveats as 2026-12-21_backtest.md. Script: `exposure_test.py`.

Strategies: trend pullback + 55-day breakout (mean-reversion left out; it failed out-of-sample). "Tuned" = RSI 25-65, SPY above its 200EMA as the gate, 4x ATR trail (found earlier on the 17 hindsight symbols). Exposure ladder raises risk per trade, notional cap, heat cap, sector risk and position count together.

| Level | Risk / trade | Notional cap | Heat cap | Max positions |
|---|---|---|---|---|
| L0 as programmed | 1% | 20% | 5% | 6 |
| L1 live tier | 2% | 20% | 5% | 6 |
| L2 | 3% | 25% | 8% | 8 |
| L3 | 5% | 33% | 12% | 10 |
| L4 | 8% | 50% | 20% | 12 |

## 40 unselected symbols (the honest test)
| Version / level | CAGR | Max DD | Avg exposure | Longest time under water |
|---|---|---|---|---|
| As programmed L0 | 3.0% | -14.4% | 32% | 1504 days |
| As programmed L4 | 7.4% | -18.7% | 42% | 505 days |
| Tuned L0 | 7.2% | -24.2% | 70% | 894 days |
| Tuned L1 | 9.2% | -19.5% | 71% | 546 days |
| Tuned L2 | 6.1% | -25.0% | 76% | 889 days |
| Tuned L3 | 7.1% | -34.7% | 78% | 1474 days |
| Tuned L4 | 7.7% | -41.7% | 79% | 1242 days |
| Equal-weight buy and hold, same stocks | 10.1% | -33.1% | 100% | |
| SPY buy and hold | 12.7% | -34.1% | 100% | 512 days |

## 17 hindsight symbols (flattered)
Tuned L0-L4: CAGR 11.2%, 11.5%, 14.9%, 14.1%, 12.3%; max DD -16.5%, -16.6%, -23.1%, -28.2%, -33.1%.

## Findings
- More exposure raised drawdown faster than return. At L3-L4 the tuned version drew down -35% to -42% (about the market's -34%) for 7-8% a year, below buy-and-hold.
- The best risk/return on unselected symbols was the tuned version at the live 2% tier: 9.2% CAGR, -19.5% max DD. Much of its gain over the as-programmed version (3.0%) comes from being invested 70% of the time instead of 32%, not from better entries.
- No version beat buying and holding the same stocks or SPY on return. The case for the bot remains smaller drawdowns, not higher profit.
- Worst drawdown for the tuned L4 version: 2020-12 to 2023-12, -41.7% (on a $102 account about $43 of paper loss), and 1,242 days under water.
- Whole-share limits, the live scan timing and the earnings blackout are not modelled.
