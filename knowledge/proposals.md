# Proposed strategy changes

Nothing here is live. The agent never applies a proposal itself. A proposal becomes eligible only after all four gates, in order:

1. Historical test on broker data, rule written down before looking at results.
2. Out-of-sample confirmation on dates not used in step 1.
3. Paper tracking: at least 20 paper decisions or 4 weeks, recorded as `kind: paper` in `decisions.jsonl`.
4. The owner approves it in chat and changes the scheduled prompts.

Format per proposal: id, date, what would change, evidence for each gate, risks, status (`draft`, `testing`, `paper`, `awaiting owner`, `approved`, `rejected`).

## Open proposals

### P-0001 (draft, 2026-12-21): a rule for BEAR-regime rebounds
- **Trigger:** owner pointed out that after the 12/15 dip (SPY close 688.57) the market rose about 5.6% to 727.32 on 12/18 while the account stayed in cash.
- **Problem:** the daily-bar BEAR filter (below a falling 200EMA) permits only SGOV/GLD, so it cannot take part in sharp rebounds. Two such weeks now: 11/9-11/13 (SPY +2.58%) and 12/15-12/18.
- **What would change (not live):** a small, capped, stop-protected entry for a defined oversold-reversal signal inside BEAR. The signal, size cap and stop would be written down BEFORE any testing.
- **Evidence so far:** none. n=2 anecdotes; hindsight on one chosen low. No historical test, out-of-sample check or paper tracking has been run. Missed upside is not realized P&L.
- **Risks:** BEAR regimes also contain long runs of failed bounces; the 12/14-12/15 days fell further after any 'oversold' reading. A rule fitted to this rebound is overfit by construction. At about $102 the account gains about $3 per 3% SPY move.
- **Status:** draft. Needs gates 1-4 above, including owner approval.

### P-0002 (draft, 2026-12-21): widen mean-reversion beyond the RANGE regime
- **Evidence (gate 1, in-sample + one split):** backtests/2026-12-21_backtest.md. RANGE-only mean-reversion = 23-31 trades in 10 years, no edge. Allowing entries in any regime where the stock is above its own rising/flat 200EMA gave 250-300 trades, TEST Calmar 0.44-0.62 vs -0.04. Best train-selected variant: z <= -1.5, RSI2 < 15, stop 1 ATR below the signal-day low, 10-day time stop, stocks only.
- **Not done:** no out-of-sample on other dates or symbols, no paper tracking, no survivorship-free universe. Test CAGR was below buy-and-hold; the case is lower drawdown, not higher profit.
- **Risks:** survivorship bias in the watchlist, slippage sensitivity, small live account.
- **Gate 2 result (2026-12-21):** FAILED. On 40 new symbols over 10 years: CAGR -1.3%, avg R -0.06, same as random entries; no stable parameter region. See backtests/2026-12-21_p0002_out_of_sample.md.
- **Status:** rejected by gate 2 (kept for the record). Relates to P-0001.

## Owner requirement for every future implementation (2026-12-21)
Whenever any proposal is implemented, each run must read the market and financial news (news_protocol.md) before opening a trade and decide whether it is bullish or bearish for the period the trade will be held. The holding period, profit target and invalidation level come from that read together with market conditions, risk management and the strategy. This step cannot be backtested (no historical news feed), so it is evaluated only in paper tracking; every paper record must store the news read and the call made.
