---
name: trader-analyst
description: >-
  Analyze Indian listed-company quarterly and annual financial results from NSE/BSE, MCA/ROC and company reports. Compare growth, margins, EPS and TTM figures and write metrics for the screener.
---

# trader-analyst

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

1. Resolve each company and its ISIN/CIN through exchange records and MCA master
   data. Read the latest exchange financial results, annual report and earnings
   release. ROC filings can corroborate statutory accounts; they are not assumed
   to be a real-time quarterly-results API.
2. Extract up to eight quarters of revenue, gross profit where applicable,
   operating profit, net income and diluted EPS. Prefer consolidated accounts;
   label standalone accounts and never mix the two in one time series.
3. Compare each quarter with the same quarter a year earlier. Report margins,
   growth and TTM values using four consecutive non-overlapping quarters only.
   Normalize lakh/crore values to INR before calculation (one lakh = 100,000;
   one crore = 10,000,000). EPS is INR per share, not lakh/crore. Handle restatements
   and share splits consistently. Mark annual-minus-nine-month Q4 as derived;
   do not subtract cumulative EPS blindly. Missing data stays null.
4. Flag exceptional items, auditor qualifications, contingent liabilities,
   related-party transactions and data lag. Use suitable bank/insurer metrics;
   do not force industrial-company margins onto them.
5. Prepare `trader/researched-metrics.json` with `companies` rows and source
   evidence for every metric (see INDIA_SOURCES.md), then validate/export:

```bash
python3 "${CLAUDE_SKILL_DIR}/facts.py" NSE:RELIANCE --input trader/researched-metrics.json --metrics trader/metrics.json
```

The helper validates identity/provenance and imports the researched numbers; it
does not scrape MCA or calculate financial statements automatically. Preserve
quarter-level source links and derivations in each row's `quarters` and
`metric_sources`. Report the quarter, growth, margins, unusual items and links.
Never label a stock cheap, expensive, a buy or a sell based on this report alone.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
