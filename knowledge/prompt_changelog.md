# Scheduled prompt changes (owner-approved)

## 2026-12-21: Owner Addendum 3 added to all four RH Bot prompts (Morning, Intraday :00, Intraday :30, Afternoon)
Approved by the owner in chat. Additive only; nothing above it was edited. Text is the "Text to add" in `strategy_rewrite_draft.md`, plus:
- Hold time frame for every trade: planned hold days, review date, target and invalidation level, set from market indicators, the strategy's own exit rules and the news (geopolitical, financial, market, political). Reviewed at each run; never widens a stop, never overrides a risk rule, never extends a hold past the strategy's exit rule.
- News bias read every run (BULLISH / NEUTRAL / BEARISH) that can only veto or shorten, never loosen a rule.
- Rebound watch: logging and paper decisions only, no new live entry type.
- Afternoon run also scores paper decisions and keeps the P-0004 paper tracking (procedure in README.md).
Rollback: restore the previous prompt text (Addendum 2 was the last section before this change) via update_trigger.
