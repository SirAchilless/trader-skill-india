---
name: trader-alerts
description: >-
  Watch Indian stock price levels, stops and verified NSE/BSE opening sessions in IST, alerting once per configured event. Use for price alerts, stop watches and exchange opening-bell checks.
---

# trader-alerts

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

## Commands and state

```bash
python3 "${CLAUDE_SKILL_DIR}/alerts.py" quote NSE:RELIANCE NSE:TCS --write
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --symbol NSE:RELIANCE --above 1500
python3 "${CLAUDE_SKILL_DIR}/alerts.py" check
python3 "${CLAUDE_SKILL_DIR}/alerts.py" clock
```

Retain price-above, price-below, percent-change, stop and opening-bell
rules, once-only alerts and reset behavior (`--help` lists the original commands).
Rules: `trader/alerts.json`; state: `trader/state/alerts.json`; prices:
`trader/prices.json`. Quotes use verified Indian Yahoo `.NS` / `.BO` mappings,
which are unofficial and may be delayed. Confirm actionable prices with NSE/BSE
or the user's Indian broker. No US quote fallback. BSE quotes require an explicit
verified `yahoo_symbol` mapping in the listing record; never guess it from a code.

Create `trader/calendar.json` from the chosen exchange's official dated trading
sessions (INDIA_SOURCES.md). Closed dates have an empty list; special sessions such
as Muhurat trading have their actual intervals. An unknown date is not assumed
open, and suppresses the opening bell. The clock identifies the configured exchange;
use separate calendar/state files when monitoring both exchanges. Refresh sessions
for exchange circular changes. A time without an offset in `--now` means IST.
An alert is information only; never executes an order.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
