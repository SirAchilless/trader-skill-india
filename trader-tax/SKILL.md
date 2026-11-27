---
name: trader-tax
description: >-
  Calculate INR cost-basis lots, FIFO gains/losses and loss-harvest proposals for Indian listed equities. Use for portfolio gains, sale estimates, recorded fills or harvesting; no US wash-sale rules.
---

# trader-tax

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

```bash
python3 "${CLAUDE_SKILL_DIR}/lots.py" report --lots
python3 "${CLAUDE_SKILL_DIR}/lots.py" sell NSE:RELIANCE 2 --price 1500
python3 "${CLAUDE_SKILL_DIR}/lots.py" harvest --min-loss 1000
```

Read cost-basis lots from `trader/portfolio.json`, prices from `trader/prices.json`
and realized sales from `trader/state/tax.json`. Costs are total INR per lot.
Use FIFO for demat stock holdings. Maintain separate portfolios per demat account;
do not combine different accounts into a single FIFO queue. `sell --record` is
only for an actual filled sale; it updates lots and logs the sale. Report the
April-March financial year and distinguish holdings over twelve months from
shorter holdings for listed shares. Verify dates and corporate-action-adjusted
basis; missing acquisition data must be resolved, not invented.

Harvesting simulates FIFO and proposes only actual FIFO losses. `--write` writes
proposals for risk review, never trades. HIFO and specific-lot selection are not
supported for this Indian demat workflow. The legacy `wash` command reports that
US wash-sale checks do not apply; it never recommends a 31-day waiting period.

This is lot arithmetic, not a tax-return engine. Verify applicable Indian tax law
for the transaction year and taxpayer before giving tax guidance. STT, charges,
grandfathering, exemptions, loss set-off/carry-forward and tax rates require
separate calculation/CA review. No rates are hardcoded. Use the official Income
Tax Department links in INDIA_SOURCES.md, never US tax rules.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
