---
name: trader-risk
description: >-
  Risk Manager. Checks every proposed order against your limits before it can
  reach the broker and blocks anything over them: blocked tickers, max order
  size, minimum order, max position percent after the fill, the cash buffer,
  margin, short sales, options and crypto (unsupported), malformed
  orders, duplicates and a daily order limit. Prints PASS or BLOCK with the
  reason for each order and records the verdicts so trader-broker only shows
  an order that passed. Use when the user says "check my orders", "is this
  safe", "risk check", "does this break my rules", "can I place this", or
  before /trader-broker, always.
---

# trader-risk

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


The Risk Manager is the gate between a proposal and the broker. Every order
written by trader-budget, trader-rebalance or trader-tax passes through it.
A BLOCK is final for that order: it does not go to the user for a yes, and
it does not go to the broker.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/check.py"             # trader/ files; writes trader/state/risk.json
python3 "${CLAUDE_SKILL_DIR}/check.py" --json
python3 "${CLAUDE_SKILL_DIR}/check.py" --no-write  # look without recording
```

## What it reads and writes

| file | what |
| --- | --- |
| `trader/orders.json` | the proposed orders |
| `trader/config.json` | the limits (trader-budget ships `config.example.json`) |
| `trader/portfolio.json` | cash and holdings; if missing, a fresh account funded with the budget |
| `trader/prices.json` | needed to size share-count orders and value holdings |
| `trader/state/broker.json` | what was placed today, for duplicates and the daily limit |
| `trader/state/risk.json` | the verdicts it writes, with a fingerprint of each exact order |

## The checks

Orders are checked in file order, as if each passed order had filled, so a
batch that is fine order by order but breaks a rule together is caught.

| check | blocks when |
| --- | --- |
| format | no symbol, side not buy or sell, missing/non-integer qty, any notional order, a limit order with no limit price |
| asset | any option, crypto or anything that is not a verified NSE/BSE Indian stock identity |
| blocked | the ticker is on the `blocked` list |
| size | under `min_order_inr` or over `max_order_inr` |
| position | the stock would be over `max_position_pct` of the account after the fill |
| cash | the buy would leave less than the cash buffer, or need margin (`allow_margin` false) |
| short | a sell of more than you hold (`allow_short` false) |
| duplicate | the same symbol and side twice in one batch, or already placed today |
| daily limit | more than `max_orders_per_day` placed today |

Warnings do not block, but say them to the user: a LIVE account, a number
sent as a number instead of a string, an advanced (bracket) order.

## Steps

1. Make sure `trader/prices.json` is fresh if any order is a share count or
   any holding needs a value (trader-alerts: `alerts.py quote --holdings --write`).
2. Run `check.py`. Exit code 0 means every order passed, 1 means at least one
   was blocked.
3. Tell the user the result in plain words, order by order. For a BLOCK, give
   the reason and the fix (a smaller amount, a different stock, or a rule the
   user may decide to change). Never change a limit yourself.
4. If the orders change in any way, run the check again. trader-broker matches
   each order to its verdict by fingerprint, so an edited order is not ready
   until it passes again, and a verdict from yesterday does not count today.


## What it never does

It never places an order, never edits an order to make it pass, never
loosens a limit, and never treats a PASS as the user's yes. A PASS only means
the order is allowed to be shown to the user.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
