---
name: trader-rebalance
description: >-
  Rebalancer. Brings the portfolio back to its target weights when it
  drifts: values every holding at current prices, works out each stock's
  drift from its target in percentage points, trades only the stocks outside
  a band (default 5 points), keeps the cash buffer and the per-stock cap,
  skips tiny trades, lists sells before buys, and writes the trades to
  trader/orders.json as proposals. Use when the user says "rebalance",
  "my portfolio drifted", "bring it back to the targets", "I added money",
  "the new Indian portfolio disclosure changed the weights", "am I overweight", or on a schedule
  (monthly or quarterly) after /trader-copycat updates the targets.
---

# trader-rebalance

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


The Rebalancer keeps the portfolio looking like the plan. Prices move, new
money arrives and a new Indian portfolio disclosure changes the weights; this skill finds the stocks
that drifted too far and proposes the trades that bring them back. It writes
proposals only: trader-risk checks them and trader-broker asks the user yes
or no for each one.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/rebalance.py"                    # the drift table, no files written
python3 "${CLAUDE_SKILL_DIR}/rebalance.py" --band 5 --write   # proposals -> trader/orders.json
python3 "${CLAUDE_SKILL_DIR}/rebalance.py" --sell-untracked   # also sell holdings not in the targets
python3 "${CLAUDE_SKILL_DIR}/rebalance.py" --json
```

## What it reads and writes

| file | what |
| --- | --- |
| `trader/portfolio.json` | cash and positions (shares); same shape as trader-tax's `portfolio.example.json` |
| `trader/prices.json` | a price for every holding and every target (trader-alerts writes it) |
| `trader/targets.json` | the target weights (trader-copycat writes it) |
| `trader/config.json` | cash buffer, cap, min and max order, `rebalance_band_pct` |
| `trader/orders.json` | the proposals it writes with `--write`, sells first |

## How it decides

- **Account value** = cash + every holding at its price.
- **Targets**: the weights renormalised over the stock sleeve (account minus
  the cash buffer), with no stock above `max_position_pct` of the account. The
  excess is shared out, the same way trader-budget does it, so a capped stock
  is not bought back over the cap every month.
- **Drift** = current percent of the account minus target percent.
- **Band**: only stocks drifting MORE than the band trade (default 5 points).
  A trade takes the stock all the way back to its target. A small band means
  more trades; a wide band means fewer.
- **Sells first**, then buys. Buys only spend cash above the buffer; if there
  is not enough, all buys are scaled down by the same share.
- Trades under `min_order_inr` are skipped. A trade over `max_order_inr` is
  cut to the max with a note to run again after it fills.
- **Untracked** holdings (not in the targets) are left alone and listed,
  unless the user asks to sell them with `--sell-untracked`.

## Steps

1. Refresh prices: trader-alerts `alerts.py quote --holdings --write`.
2. Run `rebalance.py` and show the drift table in plain words: which stocks
   are over or under, by how many points, and what it would trade.
3. Before any sell, run trader-tax (`lots.py sell TICKER SHARES`) and show
   what the sale would realize. Selling a winner can mean a tax bill.
4. If the user wants the trades: `rebalance.py --write`, then `/trader-risk`,
   then `/trader-broker`, one yes per order.


## What it never does

It never places an order, never trades inside the band to chase small
differences, never sells holdings outside the targets unless asked, and
never says a rebalance will improve returns.

## Safety

Education and tooling, not financial advice. Paper trading remains the default.
No order is placed by these scripts. Keep the original sequence: proposal,
trader-risk PASS for that exact order today, explicit user yes for that one order,
then the broker connector's separate approval. Never approve a batch on the user's
behalf or set order tools to Always allow. Live trading needs an explicitly selected
Indian broker/account and a verified mapping of this proposal to its API schema.
Keys belong in environment variables, never in the chat. Cash equities only;
no margin, shorting, leverage or derivatives in this edition.
