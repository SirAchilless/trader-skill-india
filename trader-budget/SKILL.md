---
name: trader-budget
description: >-
  Budget Manager. Sizes every position to your budget before anything is
  bought: keeps a cash buffer, caps any one stock (the excess is shared out to
  the others), drops slices under your minimum order, rounds so every rupee
  is used, supports whole shares, and writes the proposed buy
  orders to trader/orders.json as broker-neutral proposals using
  order fields (whole-share qty as a string). Nothing is placed. Use when the
  user says "I have INR 500,000", "size my trades", "how much of each should I
  buy", "manage my budget", "split my money", "keep 10% in cash", "no stock
  over 25%", "set my rules", or after /trader-copycat writes targets.
---

# trader-budget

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


The Budget Manager turns "copy this portfolio" into "buy exactly this much of
each", inside rules the user sets once. It writes proposals only. trader-risk
checks them and trader-broker asks the user yes or no for each one.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/size.py"                       # trader/targets.json + trader/config.json
python3 "${CLAUDE_SKILL_DIR}/size.py" --budget 5000 --write # write trader/orders.json
python3 "${CLAUDE_SKILL_DIR}/size.py" --whole-shares --prices trader/prices.json
python3 "${CLAUDE_SKILL_DIR}/size.py" --weights NSE:RELIANCE=22.04,NSE:TCS=17.14,NSE:INFY=12.62 --json
```

## What it reads and writes

| file | what |
| --- | --- |
| `trader/config.json` | the rules (start from `config.example.json` in this folder) |
| `trader/targets.json` | the weights to copy, written by trader-copycat (`targets.example.json` here) |
| `trader/prices.json` | required INR reference prices for whole shares (trader-alerts writes it) |
| `trader/orders.json` | the proposed buy orders it writes with `--write` |

## Step 1: set the rules once

If `trader/config.json` does not exist, copy `config.example.json` into
`trader/config.json` and ask the user for each value in plain words:

- **budget**: how much money this is for. Only money they can afford to lose.
- **cash_buffer_pct**: how much stays in cash (default 10).
- **max_position_pct**: the most any one stock may be, as a percent of the budget (default 25).
- **max_order_inr** and **min_order_inr**: the biggest and smallest single order (150000 and 500).
- **fractional**: false; Indian cash-equity proposals use whole shares only.
- **blocked**: tickers they never want to own.
- Keep **paper** true until they have watched it work on a paper account.

## Step 2: size it

```bash
python3 "${CLAUDE_SKILL_DIR}/size.py" --write
```

The maths, in order: the cash buffer comes off the top; the weights are
renormalised to 100 over the stocks that are left; any stock over the cap is
pinned at the cap and its excess is shared over the others by weight, again
until nobody is over; a slice under the minimum order is dropped and its
weight shared out; allocations are rounded to paise before buying whole shares, with
affordable remaining shares allocated without breaking the cap. Money that truly cannot be invested (every stock at its
cap, or whole shares that do not divide evenly) is shown as "left idle".

## Step 3: show the user

Show the table: ticker, weight, rupees, which stock hit the cap, the cash
buffer and what is left idle. Say where the weights came from and how old
they are (use the actual disclosure and holdings dates). Then hand over to
`/trader-risk`.


## Rules

- Proposals only. This skill never calls a broker tool.
- Never size money the user has not said is for this. Ask for the budget.
- Every number comes from the config, the targets or the prices. Nothing is guessed.
- No projections: never say what the positions will be worth or earn.
- Whole shares need real prices from `trader/prices.json`; never invent a price.

## What it never does

It never places, approves or schedules an order, never raises a limit on its
own, and never sizes options, margin or short positions.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
