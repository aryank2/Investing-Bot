# Draft rewrite: news bias step and rebound handling (2026-12-21)

Status: DRAFT for owner approval. Nothing here is in the scheduled prompts yet. It only adds checks; it never relaxes a risk rule, stop, instrument ban or entry criterion.

Written on the owner's instruction: (1) every run reads the news and forms a bullish/bearish view for the period a trade would be held; (2) fix the missed-rebound problem seen after the 12/15 dip.

## Evidence that shaped it
- Buying dips as a standalone rule has no edge on unselected stocks (P-0002: -1.3% a year, same as random entries). So the rewrite does NOT add a dip-buying entry.
- The only rule that improved results without picking stocks is staying invested while QQQ is above its 200-day average (P-0003, P-0004). It is in paper tracking.
- The news step cannot be backtested (no historical news feed). It is paper-tracked in the `news` track of P-0004.

## Text to add to the morning and intraday sequences (replaces step 2, "Quick news/event check")

(2) NEWS BIAS READ (every run, before any entry or exit decision). Follow knowledge/news_protocol.md: only primary sources or two independent outlets, date-checked; label anything else "unverified" and ignore it for decisions. Produce and log, in `news_notes`:
  a. Bias for the intended holding period: BULLISH, NEUTRAL or BEARISH, one line of reasons.
  b. Intended holding period in trading days, taken from the strategy (trend: until the trend exit; mean-reversion: up to the time stop) and shortened if scheduled events fall inside it (FOMC, CPI, PCE, jobs, the holding's earnings, expiry days).
  c. Profit target and invalidation level for any entry, with the loss at the stop in dollars and percent of the account.
  Effects:
  - BEARISH: no new entries. Existing positions keep their stops; a stop may be tightened, never widened. A verified thesis break may trigger an exit, subject to the minimum-hold rule unless hard-stop-grade.
  - NEUTRAL: strategy rules apply unchanged.
  - BULLISH: the strategy's own entry rules still must pass; the bias never creates an entry the rules do not allow and never raises size or risk.
  - FOMC or CPI day: no new entries (unchanged).
  The bias may only veto or shorten. It can never loosen a rule, add leverage, widen a stop or extend a hold beyond the strategy's exit rule.

## Text to add after the regime step: rebound watch (no new entries)
(3b) REBOUND WATCH. If SPY fell 2% or more in one day, or 4% or more over three days, or the account is in cash while SPY gains 3% or more over three days, then:
  - Read the news and classify the move as systemic (macro, rates, policy) or idiosyncratic.
  - Log a paper decision (kind `paper`) of what the current strategy allows and what a rebound entry would have returned after 5 sessions, scored by the afternoon run. This builds evidence; it places no order.
  - Report it in the morning push only (one line).
  Live entries remain governed by the active strategy only.

## When the paper test passes
If P-0004 is later approved, its entry would be: QQQ close above its 200-day average -> hold TQQQ at 50% of the account; below -> cash, subject to the news bias step above. The BEAR-regime rules (SGOV/BIL/GLD only) would be retired in the same change.
