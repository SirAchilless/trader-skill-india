---
name: trader-news
description: >-
  Monitor verified news and Indian exchange/company disclosures for NSE/BSE holdings, showing new items once and explaining which portfolio positions they touch. Use for news checks, morning briefs and portfolio monitoring.
---

# trader-news

## Indian market scope and sources

Read [Indian sources and input formats](../INDIA_SOURCES.md) before collecting data.
Only active Indian company stocks verified in the current NSE/BSE listing snapshot
may enter scans, targets, news watchlists or orders. Use `NSE:RELIANCE` or
`BSE:500325`; resolve names and provider suffixes against that snapshot first.
NIFTY and SENSEX are benchmarks or constituent universes, never stock order symbols.
For an index scan, obtain its current official constituent list, intersect with
verified stocks, and report the constituent date and any missing metrics.
Exclude overseas listings/ADRs, ETFs, funds, bonds, derivatives and crypto.
Never search, open or query SEC/EDGAR records, including for cross-listed companies.
Use MCA/ROC, NSE/BSE, SEBI, company investor relations and traceable authentic web
sources. Record the document URL, reporting period, publication date, units and
retrieval date. If access fails, report the gap and use another authentic Indian
source; never invent data or treat missing data as zero.
All money and prices are INR; timestamps and trading days use Asia/Kolkata (IST).

## Workflow

1. Read tickers from the user's request, `trader/portfolio.json`, or
   `trader/targets.json`. Search NSE/BSE announcements, company investor relations,
   SEBI and authentic news sources for those Indian companies only. Open the
   original article or filing before summarising it; unread/paywalled items remain
   unverified leads. Filings take precedence over conflicting headlines.
2. Prepare `trader/news-input.json` with `items`: each has `ticker`, `title`,
   `source_url`, `as_of`, timezone-qualified `published_at`, optional `id`, `tags`
   and `summary`. Tags retain earnings, legal, deal, capital, people and risk.
3. Run the deduplicating monitor:

```bash
python3 "${CLAUDE_SKILL_DIR}/news.py" NSE:RELIANCE NSE:TCS --input trader/news-input.json --hours 24
```

`--all` includes seen items; `--dry-run` leaves state unchanged. State lives in
`trader/state/news.json` and retains IDs for 30 days. Exit 1 means nothing new.
The script imports researched items and does not poll an undocumented filings API.
4. Brief the user per ticker: what happened, linked evidence and portfolio relevance.
   Prioritize earnings, restatements, auditor changes, defaults and delistings.
   If coverage is unavailable, say so rather than claiming there is no news.
   Suggest analyst/risk follow-up when appropriate; never trade on headlines.
Schedule only when requested, using IST and the relevant exchange calendar.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
