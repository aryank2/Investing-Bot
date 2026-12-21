# P-0003 out-of-sample test: pass criteria, written BEFORE running the test (2026-12-21)

Owner instruction (2026-12-21): test P-0003 on different dates and symbols; if it does well, replace the current strategy with it, while still reading the news each run for a bullish/bearish bias over the intended holding period.

Fresh symbols (31, never used for tuning and never looked at): ABBV ABT TMO DHR NEE UNP LOW TGT MDLZ MO PM CL SO DUK AXP GS MS BLK SCHW BKNG ISRG INTU AMAT MU LRCX KLAC ADI TJX SYK ZTS REGN (LIN dropped: ticker history gaps in the data).
Period: 2016-12-01 to 2026-12-18. Holdout dates: 2023-01-03 onward (the tuning of the RSI band and trail used 2016-2022 data on other symbols). Risk tier 2%, slippage 5 bp per side, same engine as before.

"P-0003" = pullback (RSI 25-65, stop 1 ATR below the 10-day swing low, MACD/ROC confirm, RS filter) + 55-day breakout (1.5x volume, 1 ATR stop), allowed whenever SPY closes above its 200EMA, 4x ATR chandelier trail, breakeven at 1R, exit on BEAR flip. No mean-reversion, no GLD overlay.
"As programmed" = the current strategy: regime gate (STRONG full / WEAK half risk), RSI 35-55, 3x trail, plus range mean-reversion and the GLD overlay.

## Criteria (1-6 must ALL hold on the fresh symbols; any miss means P-0003 is NOT adopted)
1. Full-period CAGR >= 6% and at least 2 points above as programmed.
2. Max drawdown shallower than -25% and shallower than equal-weight buy and hold of the same symbols.
3. Calmar >= 0.40 and above as programmed.
4. Holdout (2023-01 onward) CAGR > 0 and above as programmed; positive CAGR in at least 3 of 5 sub-periods (2016-19, 2020, 2021-22, 2023-24, 2025-26).
5. Neighbor settings (RSI band, trail, pullback tolerance, stop multiple, breakout window): at least 75% have CAGR > 0 and median Calmar >= 0.30.
6. At 0.1% slippage per side CAGR stays above 3%.
7. (Informational, not required) Does it beat a random-entry control that uses the same gate and exits? Failing this means the gain is market exposure, not entry skill.

If 1-6 pass, the replacement is made as an owner-authorized change with the news step added; if any fail, nothing live changes and the result is reported.
