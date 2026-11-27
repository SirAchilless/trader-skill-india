---
name: trader-broker
description: >-
  Render Indian stock order proposals, require an exact-order risk PASS and individual user approval, and record decisions and fills. Broker-neutral; never submits orders itself.
---

# trader-broker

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

## Workflow and tools

```bash
python3 "${CLAUDE_SKILL_DIR}/ticket.py" show
python3 "${CLAUDE_SKILL_DIR}/ticket.py" approve --index 1 --reply "yes"
python3 "${CLAUDE_SKILL_DIR}/ticket.py" decline --index 1
python3 "${CLAUDE_SKILL_DIR}/ticket.py" log
```

Reads `trader/orders.json`, `trader/config.json`, `trader/state/risk.json` and
`trader/state/broker.json`. An order is READY only when its exact fingerprint
passed risk today and it has no prior decision. Keep explicit per-ticket yes,
no blanket approval, duplicate protection and an append-only decision log.
The helper's fields are broker-neutral proposals, not a promised connector schema.
`tool: null` means no connector is configured. The default `manual-india` broker
and empty connector example intentionally require the user's actual Indian broker.

Before any live call, resolve the canonical ticker to that broker's exchange,
instrument token, delivery product, quantity, order type and validity. Verify the
connector documentation and permissions and show the final concrete ticket.
Changing the economic order requires another risk check and individual approval.
Never route Indian stocks to a US broker endpoint or substitute a different stock.
If no supported connector exists, provide the reviewed ticket for manual entry;
do not claim an order was sent. Paper mode must use simulation/paper infrastructure,
never a live endpoint just because `paper` is true in a local file.

Record `result --status placed --broker-id ...` only from the actual broker result.
Record `fill` only with confirmed executed quantity/price; it updates holdings and
FIFO tax lots. Denied or failed submissions remain logged as such.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
