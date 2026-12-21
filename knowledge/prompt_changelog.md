# Scheduled prompt changes (owner-approved)

## 2026-12-21: Owner Addendum 3 added to all four RH Bot prompts (Morning, Intraday :00, Intraday :30, Afternoon)
Approved by the owner in chat. Additive only; nothing above it was edited. Text is the "Text to add" in `strategy_rewrite_draft.md`, plus:
- Hold time frame for every trade: planned hold days, review date, target and invalidation level, set from market indicators, the strategy's own exit rules and the news (geopolitical, financial, market, political). Reviewed at each run; never widens a stop, never overrides a risk rule, never extends a hold past the strategy's exit rule.
- News bias read every run (BULLISH / NEUTRAL / BEARISH) that can only veto or shorten, never loosen a rule.
- Rebound watch: logging and paper decisions only, no new live entry type.
- Afternoon run also scores paper decisions and keeps the P-0004 paper tracking (procedure in README.md).
Rollback: restore the previous prompt text (Addendum 2 was the last section before this change) via update_trigger.

## 2026-12-21 (evening): strategy replaced by P-0003 in all four prompts (owner decision "lets do 1 and 3")
- Owner chose to run P-0003 live and keep P-0004 in paper tracking for 2 months. Owner's choice waives pre-registered criterion 4 (holdout) and gate 3 for P-0003; this is recorded in proposals.md.
- Step (5) entries replaced: trend pullback (RSI 25-65, close <= 1.02 x EMA20, up close, MACD>0 or ROC>0, stop = 10-session low - 1 ATR) or 55-day breakout on >= 1.5x volume (stop = breakout - 1 ATR), allowed whenever SPY's last completed close is above its 200EMA, at full risk; trail 4 x ATR; breakeven at 1R; BEAR-flip exit unchanged. Range mean-reversion entries and the half-risk weak-trend rule removed. SGOV/BIL/GLD stay permitted, not required, when SPY is below its 200EMA.
- Risk tiers, 20% notional cap, 5% heat cap, 6 positions, 2 per sector, 2% sector risk, earnings blackout, minimum-hold, circuit breakers and Addendum 3 unchanged.
- Rollback: reinstate the earlier step (5) (regime-gated trend: pullback RSI 35-55 to the 20EMA or 55-day breakout; RANGE mean-reversion; BEAR defensive only) and the afternoon 3 x ATR chandelier.
