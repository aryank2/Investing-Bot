# Higher risk per trade and stop quality (71 unselected symbols, 2016-12 to 2026-12)

Backtest results are NOT realized P&L. Nothing live changed. Script: `risk_level_test.py`. Symbols: the 40 and 31 not used for tuning.

## Raising the risk % alone does nothing past about 3%
With the caps unchanged (20% notional, 5% heat, 2% sector risk) the position size is set by the 20% notional cap, not by the risk %: 89% of P-0003 trades were sized at the cap. Result for P-0003: risk 3%, 4%, 5%, 6%, 8% and 10% all give the same 10.8% CAGR and -23.0% drawdown. The current strategy is the same (5.2% / -14.9% from 5% upward).

## Raising risk % together with the caps (6 positions, 2 per sector)
P-0003: CAGR 10.3% (2%), 6.6% (3%), 8.3% (4%), 7.6% (5%), 9.6% (6%), 10.5% (8%), 12.3% (10%); max drawdown -25% to -31%; time more than 10% below the peak rose from 26% of days (2%) to 34-60% of days at 4-10%. No consistent gain for the extra drawdown.
Current strategy: CAGR falls from 5.6% (2%) to 2.7% (8-10%); drawdown -17.7% to -35%.

## Stop quality
- Stop modelled as resting (fills at the stop, or at the open if the stock gaps through): P-0003 at 2% risk gets 10.3% CAGR, average losing trade -0.56R at 5% risk.
- Stop only checked at the close and sold at the next open (the worst case for a fractional position with no resting stop): 8.6% CAGR at 2% risk, average losing trade -0.74R.
- Gaps: the worst single trade lost 8.4x its planned risk (gap through the stop), at either risk level. A stop order does not cap the loss when a stock gaps; the live 3-day earnings blackout is not modelled and would remove some of these.
- At about $102 every watchlist stock needs fractional shares, and Robinhood cannot rest a stop order on a fractional share, so protection is the 30-minute scan check.
