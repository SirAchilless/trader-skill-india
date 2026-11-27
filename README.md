<div align="center">

![Trader Skill India — Indian equity research, from evidence to review](assets/banner.svg)

# Trader Skill India

**11 connected skills for researching and managing Indian equity portfolios.**

NSE & BSE stocks · MCA/ROC and exchange filings · INR · IST

[![Checks](https://github.com/SirAchilless/trader-skill-india/actions/workflows/checks.yml/badge.svg)](https://github.com/SirAchilless/trader-skill-india/actions/workflows/checks.yml)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e.svg)](LICENSE)

[Install](#install) · [Skills](#the-skills) · [Get started](#get-started) · [Data sources](INDIA_SOURCES.md) · [Contribute](CONTRIBUTING.md)

</div>

## Research with evidence. Keep control of every order.

Trader Skill India connects company research, stock screening, portfolio sizing
and risk review in one workflow. It is designed for Indian company stocks listed
on NSE and BSE, with source-linked research and explicit approval before any trade.

- **Indian stocks only.** A current, verified exchange listing gates every stock.
  Use NIFTY or SENSEX constituents as research universes, not as stock order symbols.
- **Authentic Indian sources.** Use MCA/ROC, NSE/BSE disclosures, SEBI, company
  reports and traceable financial news. SEC/EDGAR research is excluded.
- **Explainable decisions.** Screens report why each stock passes or fails;
  portfolio tools show cash buffers, position caps, drift and proposed quantities.
- **Approval stays with you.** Paper mode is the default. Scripts prepare proposals
  and logs; they do not submit orders to a brokerage.

> **Current scope:** this is an agent skill pack with Python helpers, not a live
> trading platform or an automatic ROC scraper. Research imports need verified
> source documents; live brokerage integration is not bundled.

## Install

### Claude Code plugin

In Claude Code, add this repository's marketplace and install the plugin:

```text
/plugin marketplace add SirAchilless/trader-skill-india
/plugin install trader-skill-india@trader-skill-india
```

Installed commands use the plugin namespace. For example:

```text
/trader-skill-india:trader-screener
/trader-skill-india:trader-analyst
/trader-skill-india:trader-risk
```

Example request:

> Screen the current NIFTY 50 constituents for my rules. Verify every listing,
> use authentic Indian filings, show reporting dates and missing data, and
> explain each pass or fail. Do not propose trades yet.

### Local Python tools

Requires **Python 3.8+** and Git. The helpers use the Python standard library;
there are no runtime packages to install.

```bash
git clone https://github.com/SirAchilless/trader-skill-india.git
cd trader-skill-india
python -B -m unittest discover -s tests -v
```

Keep the complete repository together: skill helpers import the root Python
modules, and instructions reference the shared source guide. Copying a single
skill folder without those files breaks those dependencies.

## The skills

| Skill | What it does |
| --- | --- |
| [Copycat](trader-copycat/SKILL.md) | Reconstruct disclosed Indian investor/fund holdings and target weights. |
| [News](trader-news/SKILL.md) | Monitor source-linked company news and exchange announcements without repeating seen items. |
| [Budget](trader-budget/SKILL.md) | Size whole-share proposals within a budget, cash buffer and position caps. |
| [Disclosure tracker](trader-pelosi/SKILL.md) | Track Indian promoter, director and insider disclosures. |
| [Analyst](trader-analyst/SKILL.md) | Structure quarterly/annual research, growth, margins and EPS for screening. |
| [Screener](trader-screener/SKILL.md) | Filter verified Indian stocks, explain results and rank candidates. |
| [Risk](trader-risk/SKILL.md) | Check exact orders against limits, cash, positions and duplicate controls. |
| [Broker tickets](trader-broker/SKILL.md) | Prepare broker-neutral tickets and record individual approvals and confirmed fills. |
| [Tax lots](trader-tax/SKILL.md) | Calculate INR FIFO lot gains/losses and April–March financial-year totals. |
| [Alerts](trader-alerts/SKILL.md) | Watch price levels and verified exchange sessions in IST. |
| [Rebalance](trader-rebalance/SKILL.md) | Propose trades when holdings move beyond a target-weight drift band. |

The disclosure tracker's command remains `trader-pelosi` for compatibility with
the original pack. In this edition it covers Indian disclosures, not US politicians.

## How the pieces connect

```mermaid
flowchart LR
    A[Authentic Indian sources] --> B[Analyst]
    B --> C[Screener]
    D[Disclosed investor holdings] --> E[Copycat]
    C --> F[User selects targets]
    E --> F
    F --> G[Budget]
    G --> H[Risk review]
    I[Rebalance or FIFO analysis] --> H
    H --> J[Individual approval]
    J --> K[Reviewed broker ticket]
```

A passing screen is a research filter, not a buy recommendation. A risk PASS is
not permission to trade. Any external execution requires a verified Indian broker
mapping and the user's approval for that exact order.

## Get started

### 1. Prepare your private working data

Read [the source guide and file schemas](INDIA_SOURCES.md). Create a local
`trader/` folder with:

| File | Purpose |
| --- | --- |
| `listings.json` | Officially verified active NSE/BSE stock identities, checked within seven days. |
| `config.json` | Your budget and limits; start from [the example](trader-budget/config.example.json). |
| `researched-metrics.json` | Source-linked financial metrics, reporting periods and derivations. |
| `prices.json` | Dated INR reference prices with provenance. |
| `targets.json` | Your explicitly selected weights, or reviewed output from Copycat. |

The `trader/` folder is ignored by Git to keep portfolio data, orders and approval
logs out of the public repository. The committed examples are schemas or
illustrations, not current financial data. There is no preloaded verified universe.

### 2. Research and screen

From the repository root, with your researched inputs ready:

```bash
python trader-analyst/facts.py NSE:RELIANCE --input trader/researched-metrics.json --metrics trader/metrics.json
python trader-screener/screen.py trader/metrics.json --rules trader-screener/rules.example.json --prices trader/prices.json --out trader/shortlist.json
```

Inspect the [example screening rules](trader-screener/rules.example.json) and set
your own thresholds. The analyst helper validates and imports researched metrics;
the agent must extract, calculate and verify those metrics from the source filings.

### 3. Review proposals

After choosing targets and confirming your budget:

```bash
python trader-budget/size.py --prices trader/prices.json --write
python trader-risk/check.py
python trader-broker/ticket.py show
```

These commands do **not** submit a trade. Review each ticket individually.
See the linked skill instructions for disclosure imports, news, alerts and rebalancing.

## Sources and boundaries

- **Identity:** verified NSE/BSE listing records; ticker syntax alone is insufficient.
- **Filings:** MCA/ROC, exchange financial results, official company reports and SEBI.
- **News:** traceable articles and announcements, checked against primary evidence.
- **Quotes:** the optional Yahoo `.NS` / `.BO` adapter is unofficial and may be delayed.
- **Calendar:** opening alerts require explicit dated exchange sessions; unknown dates
  suppress the opening bell rather than assuming the market is open.
- **Tax:** FIFO arithmetic only. Rates, fees, STT, exemptions, corporate actions and
  individual tax treatment require separate verification.

MCA access may require login, payment or manual downloads. No helper bypasses those
controls. Source availability and live broker compatibility are not covered by the
offline tests. See [INDIA_SOURCES.md](INDIA_SOURCES.md) for the full data contract.

## Development

```bash
python -B -m unittest discover -s tests -v
```

GitHub Actions runs the offline suite on Windows and Linux. Tests cover identity
filtering, INR sizing, risk checks, approval matching, disclosure deduplication,
calendar handling and FIFO arithmetic. They use synthetic fixtures and mocked
network calls; they do not certify live market data or investment outcomes.

To propose a change, read [CONTRIBUTING.md](CONTRIBUTING.md) or
[open an issue](https://github.com/SirAchilless/trader-skill-india/issues).

## Attribution and license

Indian adaptation maintained by [SirAchilless](https://github.com/SirAchilless).
Based on [Trader Skill by Jake Schincariol](https://github.com/Jakeschincariol/trader-skill).
The original copyright notice is retained in the [MIT license](LICENSE).
This community project is not affiliated with NSE, BSE, MCA or SEBI.

**Not financial or tax advice.** Verify source documents and make your own decisions.
