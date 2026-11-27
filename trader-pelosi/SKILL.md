---
name: trader-pelosi
description: >-
  Track Indian promoter, director, insider and substantial-shareholder public disclosures for NSE/BSE stocks. Retains the original command name; does not track US politicians or Congress.
---

# trader-pelosi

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

## Indian disclosure tracker

The original command name is retained for compatibility. Its Indian counterpart
tracks exchange-published insider/promoter transactions, substantial acquisitions,
shareholding changes and relevant MCA/ROC documents. It makes no claim that India
has a direct equivalent of US Congressional transaction reports.

1. Identify the actual person/entity and the Indian stocks involved.
2. Read the original NSE/BSE or SEBI disclosure; use MCA/ROC for corroborating
   company/director details. Record transaction date separately from publication
   date, category, buyer/seller, quantity and value when actually disclosed.
3. Prepare `trader/disclosures-input.json` using the news `items` schema in
   INDIA_SOURCES.md, including the disclosed transaction fields. Preserve ranges
   and missing values. Public disclosures may be delayed or partial.
4. Run:

```bash
python3 "${CLAUDE_SKILL_DIR}/ptr.py" NSE:RELIANCE --input trader/disclosures-input.json --hours 168
```

Only new items are shown, with state in `trader/state/disclosures.json`; use
`--all` or `--dry-run` as with news. Link every item. A holding change is not proof
of a dated trade, and a promoter transaction is not a buy signal. Never infer
inside information, motivations or guaranteed returns. Proposals, if requested,
still go through budget, risk and individual approval.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
