# Trader skill: Indian edition

11 linked skills for Indian NSE/BSE stocks. Original files remain in the sibling
`trader-skill-main` folder. This edition preserves the proposal -> budget -> risk
-> individual approval workflow, with Indian identities, INR, IST and authentic
Indian filings. No SEC/EDGAR search or client remains in this edition.

| Command | Role |
| --- | --- |
| /trader-copycat | Disclosed Indian investor/fund portfolios and weights |
| /trader-news | Company news and exchange announcements |
| /trader-budget | Budget, cash buffer, caps and whole-share proposals |
| /trader-pelosi | Indian insider/promoter disclosures; legacy command name |
| /trader-analyst | Indian quarterly/annual results and researched metrics |
| /trader-screener | Rules, pass/fail explanations and ranking; Indian stocks only |
| /trader-risk | Exact-order checks, limits and duplicate protection |
| /trader-broker | Broker-neutral tickets, individual approval and fill logs |
| /trader-tax | INR FIFO lots and April-March financial-year reports |
| /trader-alerts | Indian quotes, price rules and verified IST sessions |
| /trader-rebalance | Drift bands, sells first, cash buffer and proposed trades |

## Start

Read [INDIA_SOURCES.md](INDIA_SOURCES.md) for listing verification, source links,
input schemas and limitations. Prepare current `trader/listings.json` from official
exchange records. Copy `trader-budget/config.example.json` to `trader/config.json`
and set the user's budget/limits. Prepare sourced Indian metrics and INR prices.

```bash
python trader-analyst/facts.py NSE:RELIANCE --input trader/researched-metrics.json --metrics trader/metrics.json
python trader-screener/screen.py trader/metrics.json --rules trader-screener/rules.example.json --prices trader/prices.json --out trader/shortlist.json
python trader-budget/size.py --prices trader/prices.json --write
python trader-risk/check.py
python trader-broker/ticket.py show
```

The copycat/news/analyst/disclosure helpers import data the agent has researched
from authentic Indian sources. They do not automatically download ROC documents.
MCA login/paid access must be handled through permitted user access; exchange and
company reports are alternatives. An unavailable source is reported, not guessed.
The stock gate needs verified listings; examples do not activate any stocks.
There is no preconfigured live brokerage connector. Paper trading is default.

## Local install

Keep all folders and the two root Python helper modules together. In Claude Code,
add this local marketplace folder and install its Indian plugin:

```text
/plugin marketplace add C:/Users/Akhil/Desktop/Tradeskill/trader-skill-india
/plugin install trader-skill-india@trader-skill-india
```

Do not use the upstream installation URL: it installs the original US edition.
For Codex, keep this complete pack under one local skills parent so sibling
imports and source references resolve. Python 3.8+; standard library only.

## Validation

```bash
python -B -m unittest discover -s tests -v
```

Offline tests use synthetic Indian data and mock network calls. Source access,
market data availability and a live Indian broker require separate verification.
Not financial advice. Original MIT license and authorship are preserved.
