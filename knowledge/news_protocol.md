# News protocol (owner instruction, 2026-12-11)

Every run (morning, each intraday scan, afternoon) reads the news before deciding anything.
Scope: everything that can move markets: Fed/FOMC and other central banks, CPI/jobs/GDP and other
macro data, Treasury yields and rate expectations, earnings and guidance, company filings,
regulation and trade policy, geopolitics, AI/tech sector news, and crypto-market news
(as market-moving context only: crypto trading stays banned).

Accuracy rules:
- Prefer primary sources: federalreserve.gov, bls.gov, bea.gov, treasury.gov, sec.gov (8-K, 10-Q),
  company investor-relations pages, exchange notices.
- Secondary outlets (wire services, CNBC, etc.) may point to an event, but a claim that drives a
  decision must be confirmed against a primary source or at least two independent outlets.
- Check every result's date; ignore stale (prior-year) items. Note disagreement between sources.
- Unverified claims are labelled "unverified" and never veto or trigger a trade on their own;
  if a decision needs a missing or unverified fact, take the cautious action (no entry).
- Log the key items, sources and any verification gaps in news_notes.

News informs and can veto entries. It never overrides a risk rule, stop or hard ban.
