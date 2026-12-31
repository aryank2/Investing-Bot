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

### P-0003 (draft, 2026-12-21): gate trend entries on SPY above its 200EMA instead of the regime classifier
- **What would change (not live):** trend pullback and 55-day breakout entries would be allowed whenever SPY closes above its own 200EMA (full risk), instead of only in STRONG TREND (full risk) or WEAK TREND (half risk) as classified by ADX plus aligned EMAs. Companion settings tested with it: pullback RSI(14) band 25-65 instead of 35-55, and a 4x ATR chandelier trail instead of 3x. Risk %, caps, stops and the BEAR rules are unchanged.
- **Why:** the regime gate keeps the account invested about 32% of the time and entries are rare. The simpler gate keeps about 70% invested.
- **Evidence so far (gate 1 only, backtests/2026-12-21_exposure_test.md):** on 40 symbols not used for tuning, 2016-12 to 2026-12, at the live 2% tier: CAGR 9.2% and max drawdown -19.5%, versus 2.8% and -19.2% as programmed; equal-weight buy and hold of the same stocks made 10.1% with -33.1%, SPY 12.7% with -34.1%. On the 17 tuning symbols: 11.5% and -16.6%.
- **Honest reading:** most of the gain is more time invested, not better entries. It does not beat buy and hold on return. It lowers drawdown versus buy and hold, but more exposure at higher risk tiers raised drawdowns toward market levels (-35% to -42% at 5-8% risk).
- **Not done:** the RSI band and trail were chosen on the 17 tuning symbols; no separate date split on the new symbols; no survivorship-free universe; no paper tracking; earnings blackout and whole-share limits not modelled.
- **Required with any implementation:** the news bullish/bearish read described below.
- **Gate 2 result (2026-12-21):** 31 fresh symbols, pre-registered criteria: criteria 1, 2, 3, 5 and 6 passed (CAGR 8.3% vs 3.7%, drawdown -19.2%, 162/162 neighbors positive); criterion 4 FAILED (holdout 2023+ CAGR 6.1% vs 7.2% as programmed). Entries no better than random (gain is exposure). See backtests/2026-12-21_p0003_results.md.
- **Status:** ADOPTED LIVE on 2026-12-21 by explicit owner decision ("lets do 1 and 3"), which waives pre-registered criterion 4 (holdout 6.1% vs 7.2%) and gate 3 (paper tracking). Live from the 2026-12-22 morning run, replacing the regime-gated trend, range mean-reversion and BEAR-defensive entries. Rollback: restore the previous prompt step (5) text from git history of prompt_changelog.md. Expect live results below the backtest: the live watchlist is the hindsight-flattered 17 stocks plus ETFs, the account uses fractional shares with run-cadence stops, and entering one day later cut the fresh-symbol CAGR from 8.3% to 5.0%.

### P-0004 (draft, 2026-12-21): replace the stock-picking strategy with a single-fund trend rule
- **What would change (not live):** hold TQQQ at 50% of the account while QQQ's close is above its 200-day average; hold cash otherwise; exit on the first close below the average. No stock picking, no ADX regime, no mean-reversion. Unlevered alternative: QQQ at 100% above its 200-day average (12.0% / -22% out-of-sample).
- **Evidence (backtests/2026-12-21_walk_forward_search.md):** 2008-2026, 15.4% CAGR, -31.4% max drawdown, positive in all four sub-periods, smooth parameter plateau; walk-forward procedures did not beat buy-and-hold QQQ on return. About 30% of months reach +5%. Trailing stops reduced returns.
- **Not done:** fresh-date confirmation beyond this 20-year window, paper tracking (gate 3), news-bias rule untested (cannot be backtested), whole-share handling at about $100 (1 TQQQ share is about 53% of the account), gap/overnight risk of a 3x fund.
- **Status:** paper tracking started 2026-12-21 on owner instruction (procedure in README.md, log in paper_p0004.jsonl). Signal OFF at start; no real orders. Not live. Owner set a 2-month paper period: review on 2027-02-22. A trend rule trades only a few times a year, so two months may contain zero or one entry; the review will say so.

### P-0005 (draft, 2026-12-30): size pullback entries from the chandelier distance, not only the structural stop
- **What would change (not live):** P-0003 sizes a pullback entry from the structural stop (10-session low minus 1 ATR) but exits on the chandelier trail (22-session high minus 4 ATR), which for a stock sitting near its 20EMA can be far closer to price. Options to test: size from the nearer of the two stops, or skip entries where the chandelier floor is within a set fraction of ATR of the entry, or hold the structural stop until the chandelier is first reached at a profit.
- **Evidence so far:** one live case, COST (entered 12/28 at 1056.15, structural stop 979.38 = 7.3% away, chandelier at entry 1047.72 = 0.8% away; stopped out 12/30 at 1051.66 for -0.43%). n=1, no historical test, out-of-sample check or paper tracking. The existing P-0003 backtests already used the chandelier exit, so the backtested results include this behaviour; the open question is whether risk sizing and trade selection should account for it, not whether the exit is wrong.
- **Risks:** a fitted tweak on one case is overfit by construction; tighter sizing would trade smaller and may lower CAGR; the fresh-symbol backtest showed entries no better than random, so a filter may not add edge.
- **Status:** draft. Needs gates 1-4 above, including owner approval. Nothing live changes.

## Owner requirement for every future implementation (2026-12-21)
Whenever any proposal is implemented, each run must read the market and financial news (news_protocol.md) before opening a trade and decide whether it is bullish or bearish for the period the trade will be held. The holding period, profit target and invalidation level come from that read together with market conditions, risk management and the strategy. This step cannot be backtested (no historical news feed), so it is evaluated only in paper tracking; every paper record must store the news read and the call made.

### P-0005 update (2026-12-31)
Second live trade (LLY) also exited at the chandelier trail 4 sessions after entry (-0.73%, -$0.15 vs $1.28 planned at the structural stop). Chandelier floor sat 0.3% below entry. Evidence now n=2 of 2 live P-0003 trades. Status unchanged: draft, needs gates 1-4 and owner approval; nothing live changed.
