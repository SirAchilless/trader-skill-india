---
name: trader-copycat
description: >-
  Rebuild disclosed Indian investor or fund holdings as target weights, compare reporting periods and copy selected NSE/BSE stocks. Use for copying an Indian investor, fund or publicly disclosed portfolio.
---

# trader-copycat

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

1. Identify the actual reporting investor or fund. Read its official portfolio
   disclosures, AMC reports, exchange shareholding patterns and MCA/ROC filings.
   Name the reporting entity, not a celebrity the source does not identify.
2. Capture holdings in `trader/holdings.json`, with `holdings` rows containing
   `ticker`, `name`, `shares` when disclosed, `value_inr`, `as_of`, `source_url`.
   Values must be in INR and on a common valuation date; label derived values.
   A company's shareholder ownership percentage is NOT the investor's portfolio
   weight. Never turn it into one without a consistent value denominator.
3. Compare dated share counts, allowing for splits, bonuses and other corporate
   actions. A missing disclosure does not prove a sale. Never call snapshots trades.
4. Write target weights with the tool, then show the selected stock weights, date,
   exclusions and evidence before handing off to trader-budget.

```bash
python3 "${CLAUDE_SKILL_DIR}/edgar13f.py" --input trader/holdings.json --top 5 --out trader/targets.json
python3 "${CLAUDE_SKILL_DIR}/edgar13f.py" --input trader/holdings.json --previous trader/holdings-previous.json
```

The historical script filename is retained, but its implementation has no SEC
client. It imports researched Indian disclosures; it is not an MCA downloader.
Weights sum to 100 over selected disclosed stock holdings only. Deduplicate dual
listings by ISIN and choose one exchange identity before import. Say when coverage
is partial, below disclosure thresholds, stale or amended. Never promise returns
or claim an investor still owns a position today. Never invent a complete portfolio.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
